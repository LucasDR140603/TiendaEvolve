from sqlalchemy import select
from sqlalchemy.orm import Session,selectinload
from sqlalchemy.dialects.postgresql import insert as postgres_insert
import secrets
from app.models import Cart, CartItem, Category, Product,Order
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
    return db.get(Cart,token,options=[selectinload(Cart.items).selectinload(CartItem.product)])

def cart_total_cents(cart:Cart)->int:
    return sum(item.quantity*item.product.price_cents for item in cart.items)

def create_cart(db:Session)->Cart:
    cart=Cart(token=secrets.token_urlsafe(32))
    db.add(cart)
    db.commit()
    return cart

def set_cart_item(db:Session,cart:Cart,product_id:int,quantity:int=1)->Cart | None:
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