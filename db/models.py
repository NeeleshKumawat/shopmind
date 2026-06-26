from sqlalchemy import (
    Column, Integer, String, Float,
    DateTime, ForeignKey, Text, Boolean
)
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime

Base = declarative_base()


class Category(Base):
    __tablename__ = "categories"
    id          = Column(Integer, primary_key=True)
    name        = Column(String(100), unique=True)
    description = Column(Text)
    products    = relationship("Product", back_populates="category")


class Product(Base):
    __tablename__ = "products"
    id          = Column(Integer, primary_key=True)
    name        = Column(String(200))
    sku         = Column(String(50), unique=True)
    price       = Column(Float)
    stock       = Column(Integer)
    brand       = Column(String(100))
    rating      = Column(Float)
    description = Column(Text)
    is_active   = Column(Boolean, default=True)
    category_id = Column(Integer, ForeignKey("categories.id"))
    category    = relationship("Category", back_populates="products")
    order_items = relationship("OrderItem", back_populates="product")


class Customer(Base):
    __tablename__ = "customers"
    id         = Column(Integer, primary_key=True)
    name       = Column(String(200))
    email      = Column(String(200), unique=True)
    city       = Column(String(100))
    country    = Column(String(100))
    tier       = Column(String(20), default="standard")
    created_at = Column(DateTime, default=datetime.utcnow)
    orders     = relationship("Order", back_populates="customer")


class Order(Base):
    __tablename__ = "orders"
    id          = Column(Integer, primary_key=True)
    customer_id = Column(Integer, ForeignKey("customers.id"))
    status      = Column(String(50))
    total       = Column(Float)
    coupon_code = Column(String(50), nullable=True)
    created_at  = Column(DateTime, default=datetime.utcnow)
    shipped_at  = Column(DateTime, nullable=True)
    customer    = relationship("Customer", back_populates="orders")
    items       = relationship("OrderItem", back_populates="order")


class OrderItem(Base):
    __tablename__ = "order_items"
    id         = Column(Integer, primary_key=True)
    order_id   = Column(Integer, ForeignKey("orders.id"))
    product_id = Column(Integer, ForeignKey("products.id"))
    quantity   = Column(Integer)
    unit_price = Column(Float)
    order      = relationship("Order", back_populates="items")
    product    = relationship("Product", back_populates="order_items")


class Review(Base):
    __tablename__ = "reviews"
    id          = Column(Integer, primary_key=True)
    product_id  = Column(Integer, ForeignKey("products.id"))
    customer_id = Column(Integer, ForeignKey("customers.id"))
    rating      = Column(Integer)
    comment     = Column(Text)
    created_at  = Column(DateTime, default=datetime.utcnow)