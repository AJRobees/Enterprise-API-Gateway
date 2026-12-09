"""
Product Service database configuration.

Initializes the asynchronous SQLAlchemy engine and session factory
used for product database operations and provides a dependency
for obtaining database sessions.
"""
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.ext.asyncio import create_async_engine,AsyncSession,async_sessionmaker

from ..service_config import PRODUCTS_DATABASE_URL

engine = create_async_engine(PRODUCTS_DATABASE_URL,echo=False,)

AsyncSessionLocal = async_sessionmaker(autoflush=False,class_=AsyncSession, expire_on_commit=False, bind=engine)

class Base(DeclarativeBase):
    """Provide the declarative base for Product Service database models."""
    pass

async def get_db():
    """Provide an asynchronous database session for API operations."""
    async with AsyncSessionLocal() as db:
        yield db