"""Independent HTTP tests for the API gateway routes."""

import unittest
from unittest.mock import AsyncMock, patch

from fastapi import HTTPException
from fastapi.responses import JSONResponse, Response
from fastapi.testclient import TestClient

from src.app import app
from src.gateway.core.config import (
    ORDER_SERVICE_URL,
    PRODUCT_SERVICE_URL,
    USER_SERVICE_URL,
)
from src.gateway.routes import orders, products, users


USER_RESPONSE = {
    "user_id": 1,
    "username": "testuser",
    "email": "test@example.com",
    "full_name": "Test User",
    "created_on": "2026-01-01T00:00:00Z",
}
PRODUCT_RESPONSE = {
    "product_id": 1,
    "name": "Keyboard",
    "category": "Electronics",
    "price": 50,
    "stock": 10,
    "stocked_date": "2026-01-01T00:00:00Z",
}


class GatewayTests(unittest.TestCase):
    """Test gateway routing and upstream request forwarding."""

    def setUp(self):
        """Create an HTTP client for the gateway application."""
        self.client = TestClient(app)

    def tearDown(self):
        """Close the gateway HTTP client after each test."""
        self.client.close()

    @staticmethod
    def upstream_response(data, status_code=200):
        """Build a JSON response that represents an upstream service result."""
        return JSONResponse(content=data, status_code=status_code)

    def test_gateway_health(self):
        """Return the gateway's own health status."""
        response = self.client.get("/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {"Endpoint": "Gateway", "status": "Healthy"},
        )

    def test_user_health_is_forwarded(self):
        """Forward the user service health-check request."""
        upstream = {"service": "user-service", "status": "healthy"}
        with patch.object(
            users,
            "forward_service",
            new=AsyncMock(return_value=self.upstream_response(upstream)),
        ) as forward:
            response = self.client.get("/api/users/health")

        self.assertEqual(response.json(), upstream)
        forward.assert_awaited_once_with(
            service_url=USER_SERVICE_URL,
            service_method="GET",
            endpoint="/health",
            payload=None,
            authorization=None,
        )

    def test_user_registration_is_forwarded(self):
        """Forward valid user registration data to the user service."""
        payload = {
            "username": "testuser",
            "email": "test@example.com",
            "full_name": "Test User",
            "password": "secure-password",
        }
        with patch.object(
            users,
            "forward_service",
            new=AsyncMock(return_value=self.upstream_response(USER_RESPONSE, 201)),
        ) as forward:
            response = self.client.post("/api/users", json=payload)

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["user_id"], 1)
        forward.assert_awaited_once_with(
            service_url=USER_SERVICE_URL,
            service_method="POST",
            endpoint="/users",
            payload=payload,
            authorization=None,
        )

    def test_user_login_is_forwarded(self):
        """Forward user credentials and return the upstream access token."""
        payload = {"username": "testuser", "password": "secure-password"}
        token = {"access_token": "test-token", "token_type": "bearer"}
        with patch.object(
            users,
            "forward_service",
            new=AsyncMock(return_value=self.upstream_response(token)),
        ) as forward:
            response = self.client.post("/api/users/login", json=payload)

        self.assertEqual(response.json(), token)
        forward.assert_awaited_once_with(
            service_url=USER_SERVICE_URL,
            service_method="POST",
            endpoint="/users/login",
            payload=payload,
            authorization=None,
        )

    def test_current_user_request_forwards_authorization(self):
        """Forward the bearer token with the current-user request."""
        with patch.object(
            users,
            "forward_service",
            new=AsyncMock(return_value=self.upstream_response(USER_RESPONSE)),
        ) as forward:
            response = self.client.get(
                "/api/users/me",
                headers={"Authorization": "Bearer test-token"},
            )

        self.assertEqual(response.status_code, 200)
        forward.assert_awaited_once_with(
            service_url=USER_SERVICE_URL,
            service_method="GET",
            endpoint="/users/me",
            payload=None,
            authorization="Bearer test-token",
        )

    def test_user_list_is_forwarded_with_authorization(self):
        """Forward the bearer token with the user-list request."""
        with patch.object(
            users,
            "forward_service",
            new=AsyncMock(return_value=self.upstream_response([USER_RESPONSE])),
        ) as forward:
            response = self.client.get(
                "/api/users",
                headers={"Authorization": "Bearer test-token"},
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)
        forward.assert_awaited_once_with(
            service_url=USER_SERVICE_URL,
            service_method="GET",
            endpoint="/users",
            payload=None,
            authorization="Bearer test-token",
        )

    def test_get_user_by_id_is_forwarded(self):
        """Forward a request to retrieve one user by ID."""
        with patch.object(
            users,
            "forward_service",
            new=AsyncMock(return_value=self.upstream_response(USER_RESPONSE)),
        ) as forward:
            response = self.client.get("/api/users/1")

        self.assertEqual(response.status_code, 200)
        forward.assert_awaited_once_with(
            service_url=USER_SERVICE_URL,
            service_method="GET",
            endpoint="/users/1",
            payload=None,
            authorization=None,
        )

    def test_user_update_is_forwarded_with_partial_payload(self):
        """Forward only the supplied fields in a user update request."""
        payload = {"full_name": "Updated Name"}
        with patch.object(
            users,
            "forward_service",
            new=AsyncMock(return_value=self.upstream_response(USER_RESPONSE)),
        ) as forward:
            response = self.client.patch("/api/users/1", json=payload)

        self.assertEqual(response.status_code, 200)
        forward.assert_awaited_once_with(
            service_url=USER_SERVICE_URL,
            service_method="PATCH",
            endpoint="/users/1",
            payload=payload,
            authorization=None,
        )

    def test_user_delete_is_forwarded(self):
        """Forward a user deletion request and preserve its status code."""
        with patch.object(
            users,
            "forward_service",
            new=AsyncMock(return_value=Response(status_code=204)),
        ) as forward:
            response = self.client.delete("/api/users/1")

        self.assertEqual(response.status_code, 204)
        forward.assert_awaited_once_with(
            service_url=USER_SERVICE_URL,
            service_method="DELETE",
            endpoint="/users/1",
            payload=None,
            authorization=None,
        )

    def test_product_health_is_forwarded(self):
        """Forward the product service health-check request."""
        upstream = {"service": "product-service", "status": "healthy"}
        with patch.object(
            products,
            "forward_service",
            new=AsyncMock(return_value=self.upstream_response(upstream)),
        ) as forward:
            response = self.client.get("/api/products/health")

        self.assertEqual(response.json(), upstream)
        forward.assert_awaited_once_with(
            service_url=PRODUCT_SERVICE_URL,
            service_method="GET",
            endpoint="/health",
            payload=None,
        )

    def test_product_list_is_forwarded(self):
        """Forward a request to retrieve all products."""
        with patch.object(
            products,
            "forward_service",
            new=AsyncMock(
                return_value=self.upstream_response([PRODUCT_RESPONSE])
            ),
        ) as forward:
            response = self.client.get("/api/products")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()[0]["product_id"], 1)
        forward.assert_awaited_once_with(
            service_url=PRODUCT_SERVICE_URL,
            service_method="GET",
            endpoint="/products",
            payload=None,
        )

    def test_product_creation_is_forwarded(self):
        """Forward valid product data to create a product."""
        payload = {
            "name": "Keyboard",
            "category": "Electronics",
            "price": 50,
            "stock": 10,
        }
        with patch.object(
            products,
            "forward_service",
            new=AsyncMock(
                return_value=self.upstream_response(PRODUCT_RESPONSE, 201)
            ),
        ) as forward:
            response = self.client.post("/api/products", json=payload)

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["product_id"], 1)
        forward.assert_awaited_once_with(
            service_url=PRODUCT_SERVICE_URL,
            service_method="POST",
            endpoint="/products",
            payload=payload,
        )

    def test_get_product_by_id_is_forwarded(self):
        """Forward a request to retrieve one product by ID."""
        with patch.object(
            products,
            "forward_service",
            new=AsyncMock(
                return_value=self.upstream_response(PRODUCT_RESPONSE)
            ),
        ) as forward:
            response = self.client.get("/api/products/1")

        self.assertEqual(response.status_code, 200)
        forward.assert_awaited_once_with(
            service_url=PRODUCT_SERVICE_URL,
            service_method="GET",
            endpoint="/products/1",
            payload=None,
        )

    def test_product_update_is_forwarded(self):
        """Forward a product update request with its partial payload."""
        payload = {"stock": 8}
        with patch.object(
            products,
            "forward_service",
            new=AsyncMock(
                return_value=self.upstream_response(PRODUCT_RESPONSE)
            ),
        ) as forward:
            response = self.client.patch("/api/products/1", json=payload)

        self.assertEqual(response.status_code, 200)
        forward.assert_awaited_once_with(
            service_url=PRODUCT_SERVICE_URL,
            service_method="PATCH",
            endpoint="/products/1",
            payload=payload,
        )

    def test_product_delete_is_forwarded(self):
        """Forward a product deletion request and preserve its status code."""
        with patch.object(
            products,
            "forward_service",
            new=AsyncMock(return_value=Response(status_code=204)),
        ) as forward:
            response = self.client.delete("/api/products/1")

        self.assertEqual(response.status_code, 204)
        forward.assert_awaited_once_with(
            service_url=PRODUCT_SERVICE_URL,
            service_method="DELETE",
            endpoint="/products/1",
            payload=None,
        )

    def test_order_health_is_forwarded(self):
        """Forward the order service health-check request."""
        upstream = {"service": "order-service", "status": "healthy"}
        with patch.object(
            orders,
            "forward_service",
            new=AsyncMock(return_value=self.upstream_response(upstream)),
        ) as forward:
            response = self.client.get("/api/orders/health")

        self.assertEqual(response.json(), upstream)
        forward.assert_awaited_once_with(
            service_url=ORDER_SERVICE_URL,
            service_method="GET",
            endpoint="/health",
            payload=None,
        )

    def test_upstream_http_error_is_returned_by_gateway(self):
        """Return an upstream HTTP error to the gateway client."""
        with patch.object(
            products,
            "forward_service",
            new=AsyncMock(side_effect=HTTPException(status_code=503)),
        ):
            response = self.client.get("/api/products")

        self.assertEqual(response.status_code, 503)


if __name__ == "__main__":
    unittest.main()