"""
User database models.

Defines the SQLAlchemy models used to represent user account
information stored in the User Service database.
"""
from sqlalchemy import String,DateTime
from sqlalchemy.orm import mapped_column,Mapped

from datetime import datetime,UTC
from .database import Base

class User(Base):
    """Represent a user account in the User Service database."""
    __tablename__ = "users"
    user_id : Mapped[int] = mapped_column(primary_key=True, nullable=False)
    username : Mapped[str] = mapped_column(String(length=20),unique=True,nullable=False,)
    email : Mapped[str] = mapped_column(String(length=50),unique=True,nullable=False)
    password_hash : Mapped[str] = mapped_column(nullable=False)
    full_name :Mapped[str] = mapped_column(String(length=100),nullable=False)
    created_on : Mapped[datetime] = mapped_column(DateTime(timezone=True),nullable=False,default= lambda: datetime.now(tz=UTC))