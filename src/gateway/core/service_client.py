"""
Gateway service communication module.

Provides an asynchronous HTTP client for forwarding requests
to backend microservices while handling authorization headers,
upstream responses, and communication errors.
"""
import httpx

from fastapi import status,HTTPException,Response
from .config import TIMEOUT
from ...configs import get_logger

logger = get_logger("api_gateway")

async def forward_service(service_url,service_method,endpoint,payload,
                          authorization: str | None = None):
    """Forward an HTTP request to a backend service and return its response."""
    try:
        async with httpx.AsyncClient(timeout=TIMEOUT) as client:
            url = service_url.rstrip("/") + endpoint

            headers = {}
            if authorization:
                headers["Authorization"] = authorization

            logger.debug(f"Forwarding {service_method} request to {endpoint}.")

            result = await client.request(service_method,url,json=payload,headers=headers)
            response = Response(content=result.content,status_code=result.status_code,headers=result.headers)
            logger.debug(f"Upstream response received: {result.status_code}.")
            return response
        
    except httpx.TimeoutException:
        logger.error(f"Upstream request timed out: {endpoint}.")
        raise HTTPException(status_code=status.HTTP_504_GATEWAY_TIMEOUT)

    except httpx.RequestError:
        logger.exception(f"Unable to communicate with upstream service: {endpoint}.")
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE)
