"""
Order API Gateway routes.

Forwards order-related requests to the Order Service
through the shared asynchronous service communication module.
"""
from fastapi import APIRouter

from ..core.service_client import forward_service
from ..core.config import ORDER_SERVICE_URL

router = APIRouter(prefix="/api/orders")

@router.get("/health")
async def forward_order_health():
    """Forward the Order Service health-check request."""
    response =  await forward_service(
        service_url=ORDER_SERVICE_URL,
        service_method="GET",
        endpoint="/health",
        payload=None
    )

    return response