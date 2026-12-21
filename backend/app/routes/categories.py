from fastapi import APIRouter, Depends
from app.models import Category
from sqlalchemy.orm import Session
from app.routes.products import product_to_dict
from app.db import get_db
from app import services
router=APIRouter(prefix="/categories")
def category_to_dict(category:Category)->dict:
    return {
        "id":category.id,
        "name":category.name
    }
@router.get("")
async def get_categories(db:Session=Depends(get_db)):
    return [category_to_dict(c) for c in services.get_categories(db)]