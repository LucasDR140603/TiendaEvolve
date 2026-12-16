from fastapi import APIRouter, Depends, HTTPException, Header, Request
from sqlalchemy.orm import Session
from app import services
from app.db import get_db
from app.models import Cart
from app.observability import fingerprint
from app.routes.shared import absolute_url
router=APIRouter(prefix="/cart",tags=["cart"])

def current_tag(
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
@router.post("",status_code=201)
def create_cart(request:Request,db:Session=Depends(get_db)):
    cart=services.create_cart(db)
    return cart_to_dict(cart,request)