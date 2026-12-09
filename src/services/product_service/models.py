"""
SQLAlchemy database models for the application.

This module defines the database tables and their mapped attributes.
"""
from sqlalchemy import String,DateTime
from sqlalchemy.orm import Mapped,mapped_column

from datetime import datetime,UTC
from .database import Base

class Product(Base):

    __tablename__ = "products"
    product_id : Mapped[int] = mapped_column(primary_key=True,nullable=False)
    name : Mapped[str] = mapped_column(String(length=100),nullable=False)
    category : Mapped[str] = mapped_column(String(length=100),nullable=False)
    price : Mapped[int] = mapped_column(nullable=False)
    stock : Mapped[int] = mapped_column(nullable=False)

    stocked_date : Mapped[datetime] = mapped_column(DateTime(timezone=True),default= lambda: datetime.now(UTC))