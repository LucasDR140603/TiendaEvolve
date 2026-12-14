from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Product
class ProductoNoEncontrado(Exception):
    pass
def get_product(db:Session,product_id:int)->Product | None:
    p=db.get(Product,product_id)
    if p is None:
        raise ProductoNoEncontrado(product_id)
    return p

def get_products(db:Session,category:str | None,cursor:int,limit:int)->tuple[list[Product],int | None]:
    query=select(Product).where(Product.id>cursor)
    if category is not None:
        query=query.where(Product.category==category)
    rows=list(db.scalars(query.order_by(Product.id).limit(limit+1)))
    if len(rows)>limit:
        page=rows[:limit]
        return page,page[-1].id
    return rows,None