from datetime import timedelta,datetime, timezone

from sqlalchemy import select,delete,update
from sqlalchemy.orm import Session,selectinload
from sqlalchemy.exc import IntegrityError
from sqlalchemy.dialects.postgresql import insert as postgres_insert
import secrets
from app.models import Address, Cart, CartItem, Category, OrderItem, Product,Order, ProductPriceHistory, User, UserSession
from app.config import PLACEHOLDER_CUSTOMER_EMAIL
from app.security import DUMMY_HASH, hash_password,verify_password
from app.schemas import AddressIn

SESSION_LIFETIME=timedelta(hours=24)
class ProductoNoEncontrado(Exception):
    pass
def get_product(db:Session,product_id:int)->Product:
    p=db.get(Product,product_id)
    if p is None:
        raise ProductoNoEncontrado(product_id)
    return p

def get_products(db:Session,category:str | None,cursor:int,limit:int)->tuple[list[Product],int | None]:
    query=select(Product).where(Product.id>cursor)
    if category is not None:
        query=query.join(Product.category).where(Category.name==category)
    rows=list(db.scalars(query.order_by(Product.id).limit(limit+1)))
    if len(rows)>limit:
        page=rows[:limit]
        return page,page[-1].id
    return rows,None

def get_cart(db:Session,token:str)->Cart | None:
    return db.scalars(
        select(Cart)
        .where(Cart.token == token)
        .options(selectinload(Cart.items).joinedload(CartItem.product))
    ).first()

def cart_total_cents(cart:Cart)->int:
    return sum(item.quantity*item.product.price_cents for item in cart.items)

def create_cart(db:Session)->Cart:
    cart=Cart(token=secrets.token_urlsafe(32))
    db.add(cart)
    db.commit()
    return cart

def set_cart_item(db:Session,cart:Cart,product_id:int,quantity:int)->Cart | None:
    product=db.get(Product,product_id)
    if product is None:
        return None
    if quantity>product.stock:
        raise ValueError(
            f"Insuficient stock for {product.name}: "
            f"{product.stock} left, {quantity} requested"
        )
    db.execute(
        postgres_insert(CartItem)
        .values(cart_token=cart.token,product_id=product_id,quantity=quantity)
        .on_conflict_do_update(
            index_elements=[CartItem.cart_token,CartItem.product_id],
            set_={"quantity":quantity}
        )
    )
    db.commit()
    return get_cart(db,cart.token)

def remove_cart_item(db:Session,cart:Cart,product_id:int)->bool:
    result=db.execute(
        delete(CartItem).where(
            CartItem.cart_token==cart.token,CartItem.product_id==product_id
        )
    )
    db.commit()
    return result.rowcount > 0 #type:ignore

def get_order(db:Session,order_id:int)->Order | None:
    return db.get(Order,order_id)

def create_order(db:Session,cart:Cart)->Order:
    if not cart.items:
        raise ValueError("The cart is empty")
    products={
        product.id:product
        for product in db.scalars(
            select(Product)
            .where(Product.id.in_([item.product_id for item in cart.items]))
            .order_by(Product.id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )
    }
    for item in cart.items:
        product=products[item.product_id]
        if item.quantity>product.stock:
            raise ValueError(
                f"Insufficient stock for {product.name}: "
                f"{product.stock} left, {item.quantity} requested"
            )
    order=Order(
        customer_email=PLACEHOLDER_CUSTOMER_EMAIL,
        total_cents=sum(
            products[item.product_id].price_cents*item.quantity for item in cart.items
        ),
        items=[
            OrderItem(
                product_id=item.product_id,
                quantity=item.quantity,
                price_cents=products[item.product_id].price_cents
            )
            for item in cart.items
        ]
    )
    for item in cart.items:
        products[item.product_id].stock-=item.quantity
    db.add(order)
    db.delete(cart)
    db.commit()
    return order

def get_categories(db:Session)->list[Category]:
    return list(db.scalars(select(Category)))

def get_user_by_session(db:Session,token:str)->User | None:
    sesion=db.get(UserSession,token)
    if sesion is None:
        return None
    return db.get(User,sesion.user_id)

def register(db:Session,email:str,password:str,fullname:str)->User | None:
    user=User(
        email=email,
        password_hash=hash_password(password),
        full_name=fullname
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        return None
    db.refresh(user)
    return user

def login(db:Session,email:str,password:str)->UserSession | None:
    user=db.scalars(select(User).where(User.email==email)).first()
    password_matches=verify_password(password,user.password_hash if user else DUMMY_HASH)
    if user is None or not password_matches:
        return None
    session = UserSession(
        token=secrets.token_urlsafe(32),  # same idea as the cart token: long and random
        user_id=user.id,
        expires_at=datetime.now(timezone.utc) + SESSION_LIFETIME,
    )
    db.add(session)
    db.commit()
    return session

def logout(db: Session, token: str) -> None:
    db.execute(delete(UserSession).where(UserSession.token == token))
    db.commit()

def get_active_address(db:Session,user:User,is_billing:bool)->Address | None:
    return db.scalars(
        select(Address).where(
            Address.user_id==user.id,
            Address.is_billing==is_billing,
            Address.is_active.is_(True),
        )
    ).first()

def list_addresses(db:Session, user:User)->list[Address]:
    return list(
        db.scalars(
            select(Address)
            .where(Address.user_id==user.id,Address.is_active.is_(True))
            .order_by(Address.is_billing)
        )
    )

def save_address(db:Session, user:User,is_billing:bool,data:AddressIn)->Address:
    db.execute(
        update(Address)
        .where(
            Address.user_id == user.id,
            Address.is_billing == is_billing,
            Address.is_active.is_(True),
        )
        .values(is_active=False)
    )
    address = Address(
        user_id=user.id,
        is_billing=is_billing,
        is_active=True,
        recipient_name=data.recipient_name,
        street=data.street,
        city=data.city,
        postal_code=data.postal_code,
        country=data.country.upper(),
    )
    db.add(address)
    db.commit()
    return address

def deactivate_address(db:Session,user:User,is_billing:bool)->bool:
    result = db.execute(
        update(Address)
        .where(
            Address.user_id == user.id,
            Address.is_billing == is_billing,
            Address.is_active.is_(True),
        )
        .values(is_active=False)
    )
    db.commit()
    return result.rowcount > 0 #type:ignore

def list_price_history(db:Session,product_id:int)->list[ProductPriceHistory] | None:
    if db.get(Product,product_id) is None:
        return None
    return list(db.scalars(
        select(ProductPriceHistory)
        .where(ProductPriceHistory.product_id==product_id)
        .order_by(ProductPriceHistory.changed_at, ProductPriceHistory.id)
    ))