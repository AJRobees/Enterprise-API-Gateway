"""Unit tests for the user service endpoints."""

import os
import unittest

from fastapi import HTTPException
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

os.environ.setdefault("SECRET_KEY", "unit-test-secret-key-for-jwt-tests-32")

from src.services.user_service import app as user_service
from src.services.user_service.database import Base
from src.services.user_service.schemas import UserCreate, UserLogin


class UserServiceTests(unittest.IsolatedAsyncioTestCase):
    """Test user service behavior with an isolated in-memory database."""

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

    async def test_health_check_returns_healthy_status(self):
        """Return the user service health status."""
        result = await user_service.user_health()

        self.assertEqual(
            result,
            {"service": "user-service", "status": "healthy"},
        )

    async def test_register_user_hashes_password_and_saves_user(self):
        """Persist a new user with a hashed password."""
        user_data = UserCreate(
            username="testuser",
            email="test@example.com",
            full_name="Test User",
            password="secure-password",
        )

        result = await user_service.register_user(user_data, self.db)

        self.assertIsNotNone(result.user_id)
        self.assertNotEqual(result.password_hash, user_data.password)
        self.assertEqual(result.username, user_data.username)

    async def test_register_user_rejects_duplicate_username(self):
        """Reject a registration that reuses an existing username."""
        first_user = UserCreate(
            username="taken",
            email="first@example.com",
            full_name="Test User",
            password="secure-password",
        )
        duplicate_user = UserCreate(
            username="taken",
            email="new@example.com",
            full_name="Another User",
            password="secure-password",
        )
        await user_service.register_user(first_user, self.db)

        with self.assertRaises(HTTPException) as error:
            await user_service.register_user(duplicate_user, self.db)

        self.assertEqual(error.exception.status_code, 409)
        self.assertEqual(error.exception.detail, "Username already exists.")

    async def test_login_returns_access_token_for_valid_credentials(self):
        """Issue a bearer token when valid credentials are supplied."""
        await user_service.register_user(
            UserCreate(
                username="testuser",
                email="test@example.com",
                full_name="Test User",
                password="secure-password",
            ),
            self.db,
        )
        credentials = UserLogin(username="testuser", password="secure-password")

        result = await user_service.login_user(credentials, self.db)

        self.assertTrue(result["access_token"])
        self.assertEqual(result["token_type"], "bearer")


if __name__ == "__main__":
    unittest.main()