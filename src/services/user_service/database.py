"""
User Service database configuration.

Initializes the asynchronous SQLAlchemy engine and session factory
used for database operations and provides a dependency for obtaining
database sessions.
"""
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.ext.asyncio import create_async_engine,AsyncSession,async_sessionmaker

from ..service_config import USERS_DATABASE_URL

engine = create_async_engine(USERS_DATABASE_URL,echo= False)

AsyncSessionLocal = async_sessionmaker(bind=engine,autoflush=False,expire_on_commit=False,class_=AsyncSession)

class Base(DeclarativeBase):
    """Provide the declarative base for User Service database models."""
    pass

async def get_user_db():
    """Provide an asynchronous database session for API operations."""
    async with AsyncSessionLocal() as db:
        yield db