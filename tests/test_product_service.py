"""Unit tests for the product service endpoints."""

import unittest

from fastapi import HTTPException
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from src.services.product_service import app as product_service
from src.services.product_service.database import Base
from src.services.product_service.models import Product
from src.services.product_service.schemas import ProductCreate


class ProductServiceTests(unittest.IsolatedAsyncioTestCase):
    """Test product service behavior with an isolated in-memory database."""

    async def asyncSetUp(self):
        """Create an isolated in-memory database for this test."""
        self.engine = create_async_engine("sqlite+aiosqlite:///:memory:")
        async with self.engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)

        session_factory = async_sessionmaker(
            self.engine,
            expire_on_commit=False,
        )
        self.db = session_factory()

    async def asyncTearDown(self):
        """Close the test session and dispose of its in-memory database."""
        await self.db.close()
        await self.engine.dispose()

    def setUp(self):
        """Clear shared product cache state before each test."""
        product_service.cache.clear_cache()

    async def test_health_check_returns_healthy_status(self):
        """Return the product service health status."""
        result = await product_service.product_health()

        self.assertEqual(
            result,
            {"service": "product-service", "status": "healthy"},
        )

    async def test_add_product_saves_product_and_clears_cache(self):
        """Persist a product and invalidate cached product data."""
        product_data = ProductCreate(
            name="Keyboard",
            category="Electronics",
            price=50,
            stock=10,
        )
        product_service.cache.set_cache("stale", "value")

        result = await product_service.add_product(product_data, self.db)

        self.assertIsNotNone(result.product_id)
        self.assertEqual(result.name, "Keyboard")
        self.assertIsNone(product_service.cache.get_cache("stale"))

    async def test_read_product_returns_product_details(self):
        """Return details for a product stored in the test database."""
        product = await product_service.add_product(
            ProductCreate(
                name="Mouse",
                category="Electronics",
                price=25,
                stock=4,
            ),
            self.db,
        )

        result = await product_service.read_product(product.product_id, self.db)

        self.assertEqual(result["product_id"], product.product_id)
        self.assertEqual(result["name"], "Mouse")

    async def test_read_missing_product_returns_not_found(self):
        """Return a not-found error when the requested product is absent."""
        with self.assertRaises(HTTPException) as error:
            await product_service.read_product(404, self.db)

        self.assertEqual(error.exception.status_code, 404)
        self.assertEqual(error.exception.detail, "Product not found!")


if __name__ == "__main__":
    unittest.main()
