from typing import Annotated

from fastapi import APIRouter, Path, Query, Depends,Request
from sqlalchemy.orm import Session
from app import services
from app.db import get_db
from app.models import Product
from app.routes.shared import absolute_url
router=APIRouter(prefix='/products')
def product_to_dict(request:Request,p:Product)->dict:
    return {
        "id":p.id,
        "name":p.name,
        "description":p.description,
        "category":p.category.name,
        "price_cents":p.price_cents,
        "stock":p.stock,
        "image_url":absolute_url(request,p.image_url)
    }
@router.get('/')
async def get_products(request:Request,category:str | None=None,limit:int=Query(12,ge=1,le=100),cursor:int=Query(0,ge=0),db:Session=Depends(get_db)):
    products,next_cursor=services.get_products(db,category,cursor,limit)
    return {"items":[product_to_dict(request,p) for p in products],"next_cursor":next_cursor}

@router.get('/{product_id}')
async def get_product(product_id,db:Session=Depends(get_db)):
    product=services.get_product(db,product_id)
    return product