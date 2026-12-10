from datetime import datetime

from sqlalchemy.orm import DeclarativeBase,Mapped,mapped_column,relationship
from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Identity, String, Text, func, text
class Base(DeclarativeBase):
    pass

class Category(Base):
    __tablename__='categories'
    id:Mapped[int]=mapped_column(Identity(),primary_key=True)
    name:Mapped[str]=mapped_column(String(50),unique=True)
    products:Mapped[list["Product"]]=relationship(back_populates='category')
class Product(Base):
    __tablename__='products'
    __table_args__=(
        CheckConstraint("price_cents>=0",name="ck_products_price_cents"),
        CheckConstraint("stock>=0",name="ck_products_stock")
    )
    id:Mapped[int]=mapped_column(Identity(),primary_key=True)
    name:Mapped[str]=mapped_column(String(200),unique=True)
    description:Mapped[str]=mapped_column(Text,server_default="")
    category_id:Mapped[int]=mapped_column(ForeignKey("categories.id",name="fk_products_category_id"),index=True)
    price_cents:Mapped[int]
    stock:Mapped[int]=mapped_column(server_default="0")
    image_url:Mapped[str]=mapped_column(Text)
    created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),server_default=func.now())
    category:Mapped["Category"]=relationship(back_populates='products')
