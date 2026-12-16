from sqlalchemy import select
from sqlalchemy.orm import Session,selectinload
import secrets
from app.models import Cart, CartItem, Category, Product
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