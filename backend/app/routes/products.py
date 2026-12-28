from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, Query, Depends,Request
from sqlalchemy.orm import Session
from app import services
from app.db import get_db
from app.models import Product, ProductPriceHistory
from app.routes.shared import absolute_url,error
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
def price_change_to_dict(change: ProductPriceHistory) -> dict:
    return {
        "changed_at": change.changed_at,
        "previous_price_cents": change.previous_price_cents,
        "price_cents": change.price_cents,
    }
@router.get('/')
def get_products(request:Request,category:str | None=None,limit:int=Query(12,ge=1,le=100),cursor:int=Query(0,ge=0),db:Session=Depends(get_db)):
    products,next_cursor=services.get_products(db,category,cursor,limit)
    return {"items":[product_to_dict(request,p) for p in products],"next_cursor":next_cursor}

@router.get('/{product_id}',responses={404:error("No product with that id")})
def get_product(product_id,db:Session=Depends(get_db)):
    product=services.get_product(db,product_id)
    return product

@router.get("/{product_id}/price-history",responses={404:error("No product with that id. A product with no price changes is 200 []")})
def get_price_history(product_id:int,db:Session=Depends(get_db)):
    history=services.list_price_history(db,product_id)
    if history is None:
        raise HTTPException(404,f"Product {product_id} not found")
    return [price_change_to_dict(change) for change in history]