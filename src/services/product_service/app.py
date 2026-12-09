"""
Product Service application module.

Provides product creation, retrieval, updating, and deletion
through asynchronous API endpoints.
Uses SQLAlchemy for database operations and in-memory caching
to reduce repeated database reads.
"""
from fastapi import FastAPI,Depends,HTTPException,Response,status
from .schemas import ProductCreate,ProductResponse,ProductUpdate

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from contextlib import asynccontextmanager

from . import models
from .database import Base,engine,get_db

from ...configs import get_logger
from ...cache import MemoryCache

logger = get_logger("product_service")
cache = MemoryCache()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage Product Service startup and shutdown operations, including database 
    initialization and engine disposal."""
    logger.info("Starting Product Service.")
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    logger.info("Product database initialized.")

    yield

    await engine.dispose()
    logger.info("Product Service shutdown completed.")

app = FastAPI(
    title="Product Service",
    version="0.1.0",
    lifespan=lifespan
    )


@app.get(path="/health")
async def product_health():
    """Return the health status of the Product Service."""
    logger.info("Product Service health check requested.")
    return {"service" : "product-service","status":"healthy"}

@app.get("/products",response_model=list[ProductResponse])
async def get_products(db: AsyncSession = Depends(get_db)):
    """Retrieve all products ordered by their product IDs."""
    key = "products"
    cache_result = cache.get_cache(key)
    if cache_result is not None:
        return cache_result

    result = await db.execute(select(models.Product).order_by(models.Product.product_id))
    products= result.scalars().all()

    if products is not None:
        cache.set_cache(key,products)
    return products

@app.post("/products",response_model=ProductResponse,status_code=status.HTTP_201_CREATED)
async def add_product(product: ProductCreate,db: AsyncSession = Depends(get_db)):
    """Create a new product and store it in the database."""
    logger.info("Product creation requested.")
    new_product = models.Product(
        name = product.name,
        category = product.category,
        price = product.price,
        stock = product.stock,
    )

    db.add(new_product)
    await db.commit()
    await db.refresh(new_product)
    logger.info("Product created successfully.")
    cache.clear_cache()
    return new_product

@app.get("/products/{product_id}",response_model=ProductResponse)
async def read_product(product_id: int, db: AsyncSession = Depends(get_db)):
    """Retrieve a specific product by its ID."""

    key = f"product_{product_id}"
    cache_result = cache.get_cache(key)
    if cache_result is not None:
        return ProductResponse.model_validate(cache_result).model_dump()
    
    result = await db.execute(select(models.Product).where(models.Product.product_id == product_id))
    product= result.scalars().first()

    if product:
        product_data = (ProductResponse.model_validate(product)).model_dump()
        logger.debug("Product retrieved successfully.")
        cache.set_cache(key,product_data)
        return product_data
    
    logger.warning("Requested product not found.")
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Product not found!")

@app.patch("/products/{product_id}",response_model=ProductResponse)
async def update_product(product_id: int, product_data:ProductUpdate, db: AsyncSession = Depends(get_db)):
    """Update the details of an existing product."""
    result = await db.execute(select(models.Product).where(models.Product.product_id == product_id))
    product= result.scalars().first()

    if not product:
        logger.warning("Requested product not found.")
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Product not found!")
    
    update_data = product_data.model_dump(exclude_unset=True)

    for field,value in update_data.items():
        setattr(product,field,value)

    await db.commit()
    await db.refresh(product)
    logger.info("Product updated successfully.")
    cache.clear_cache()
    return product

@app.delete("/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(product_id: int, db: AsyncSession = Depends(get_db)):
    """Delete an existing product from the database."""
    result = await db.execute(select(models.Product).where(models.Product.product_id == product_id))
    product= result.scalars().first()

    if not product:
        logger.warning("Requested product not found.")
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Product not found!")

    await db.delete(product)
    await db.commit()
    logger.info("Product deleted successfully.")
    cache.clear_cache()
    return Response(status_code=status.HTTP_204_NO_CONTENT)