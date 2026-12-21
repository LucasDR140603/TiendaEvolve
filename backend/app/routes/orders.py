from fastapi import APIRouter, Depends, HTTPException, Response

from app.models import Order,Cart
from app.db import get_db
from sqlalchemy.orm import Session
from app import services
from app.routes.cart import current_cart
from app.observability import fingerprint
router=APIRouter(prefix="/orders",tags=["orders"])
def order_to_dict(order:Order)->dict:
    return {
        "id":order.id,
        "customer_email":order.customer_email,
        "status":order.status,
        "total_cents":order.total_cents,
        "created_at":order.created_at.isoformat(),
        "items":[
            {
                "product_id":item.product_id
            }
            for item in order.items
        ]
    }
@router.get("/{order_id}")
async def get_order(order_id:int,db:Session=Depends(get_db)):
    order=services.get_order(db,order_id)
    if order is None:
        raise HTTPException(404,f"Order {order_id} not found")
    return order_to_dict(order)

@router.post("",status_code=201)
async def create_order(response:Response,cart:Cart=Depends(current_cart),db:Session=Depends(get_db)):
    cart_ref=fingerprint(cart.token)
    try:
        order=services.create_order(db,cart)
    except ValueError as e:
        raise HTTPException(409,str(e))
    
    response.headers["Location"]=f"/orders/{order.id}"
    return order_to_dict(order)