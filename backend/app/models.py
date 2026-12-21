from datetime import datetime

from sqlalchemy.orm import DeclarativeBase,Mapped,mapped_column,relationship
from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Identity, String, Text, func, text
class Base(DeclarativeBase):
    pass
class Cart(Base):
    __tablename__="carts"
    token:Mapped[str]=mapped_column(primary_key=True)
    created_at:Mapped[datetime]=mapped_column(server_default=func.now())
    items:Mapped[list["CartItem"]]=relationship(back_populates="cart")
class CartItem(Base):
    __tablename__="cart_items"
    __table_args__=(CheckConstraint("quantity>0",name="ck_cart_items_quantity"),)
    cart_token:Mapped[str]=mapped_column(ForeignKey("carts.token",ondelete="CASCADE"),primary_key=True)
    product_id:Mapped[int]=mapped_column(ForeignKey("products.id"),primary_key=True)
    quantity:Mapped[int]
    cart:Mapped["Cart"]=relationship(back_populates="items")
    product:Mapped["Product"]=relationship()
class Order(Base):
    __tablename__="orders"
    __table_args__=(CheckConstraint("total_cents>0",name="ck_order_total_positive"),)
    id:Mapped[int]=mapped_column(primary_key=True)
    customer_email:Mapped[str]
    status:Mapped[str]
    total_cents:Mapped[int]
    created_at:Mapped[datetime]=mapped_column(server_default=func.now())
    items:Mapped[list["OrderItem"]]=relationship(back_populates="order")
class OrderItem(Base):
    __tablename__="order_items"
    __table_args__=(CheckConstraint("quantity>0",name="ck_item_quantity_positive"),)
    id:Mapped[int]=mapped_column(primary_key=True)
    order_id:Mapped[int]=mapped_column(ForeignKey("orders.id"))
    product_id:Mapped[int]=mapped_column(ForeignKey("products.id"))
    quantity:Mapped[int]
    price_cents:Mapped[int]
    order:Mapped["Order"]=relationship(back_populates="items")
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
class User(Base):
    __tablename__="users"
    id:Mapped[int]=mapped_column(Identity(),primary_key=True)
    email:Mapped[str]=mapped_column(unique=True)
    password_hash:Mapped[str]=mapped_column(unique=True)
    full_name:Mapped[str]
    created_at:Mapped[datetime]=mapped_column(server_default=func.now())
class UserSession(Base):
    __tablename__="sessions"
    token:Mapped[str]=mapped_column(primary_key=True)
    user_id:Mapped[int]=mapped_column(ForeignKey("users.id",name="fk_sessions_user_id"),index=True)
    expires_at:Mapped[datetime]