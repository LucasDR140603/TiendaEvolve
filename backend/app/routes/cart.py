from fastapi import APIRouter, Depends, HTTPException, Header, Request
from sqlalchemy.orm import Session
from app import services
from app.db import get_db
from app.models import Cart
from app.observability import fingerprint
from app.routes.shared import absolute_url
from app.schemas import QuantityIn
router=APIRouter(prefix="/cart",tags=["cart"])

def current_cart(
    request:Request,
    x_cart_token:str=Header(),
    db:Session=Depends(get_db)
)->Cart:
    cart=services.get_cart(db,x_cart_token)
    if cart is None:
        raise HTTPException(404,"Cart not found")
    return cart

def cart_summary(cart:Cart)->dict:
    return {
        "shop.cart_ref":fingerprint(cart.token),
        "shop.cart_lines":len(cart.items),
        "shop.cart_units":sum(item.quantity for item in cart.items),
        "shop.cart_total_cents":services.cart_total_cents(cart)
    }

def cart_to_dict(cart:Cart,request:Request)->dict:
    return {
        "token":cart.token,
        "items":[
            {
                "product_id":item.product_id,
                "name":item.product.name,
                "image_url":absolute_url(request,item.product.image_url),
                "price_cents":item.product.price_cents,
                "quantity":item.quantity,
                "subtotal_cents":item.product.price_cents*item.quantity
            }
            for item in cart.items
        ],
        "total_cents":services.cart_total_cents(cart)
    }
    
@router.get("")
async def get_cart(request:Request,cart:Cart=Depends(current_cart)):
    return cart_to_dict(cart,request)

@router.post("",status_code=201)
async def create_cart(request:Request,db:Session=Depends(get_db)):
    cart=services.create_cart(db)
    return cart_to_dict(cart,request)

@router.put("/items/{product_id}")
def set_cart_item(product_id:int,body:QuantityIn,request:Request,cart:Cart=Depends(current_cart),db:Session=Depends(get_db)):
    try:
        updated=services.set_cart_item(db,cart,product_id,body.quantity)
    except ValueError as e:
        raise HTTPException(409,str(e))
    if updated is None:
        raise HTTPException(404,f"Product {product_id} not found")
    return cart_to_dict(updated,request)

@router.delete("/items/{product_id}")
def remove_cart_item(product_id:int,request:Request,cart:Cart=Depends(current_cart),db:Session=Depends(get_db)):
    if not services.remove_cart_item(db,cart,product_id):
        raise HTTPException(404,F"Product {product_id} is not in the cart")
    
    updated=services.get_cart(db,cart.token)
    assert updated
    return cart_to_dict(updated,request)