"""
Product API Gateway routes.

Forwards product creation, retrieval, updating, and deletion
requests to the Product Service.
"""
from fastapi import APIRouter

from ..schemas.products_schema import ProductUpdate,ProductCreate,ProductResponse

from ..core.service_client import forward_service
from ..core.config import PRODUCT_SERVICE_URL

router = APIRouter(prefix="/api/products")

@router.get("/health")
async def forward_product_health():
    """Forward the Product Service health-check request."""
    response =  await forward_service(
        service_url=PRODUCT_SERVICE_URL,
        service_method="GET",
        endpoint="/health",
        payload=None
    )
    return response

@router.get("",response_model=list[ProductResponse])
async def forward_get_products():
    """Forward a request to retrieve the product list."""
    response =  await forward_service(
        service_url=PRODUCT_SERVICE_URL,
        service_method="GET",
        endpoint="/products",
        payload=None
    )
    return response

@router.post("",response_model=ProductResponse)
async def forward_new_product(product_data : ProductCreate):
    """Forward a request to create a new product."""
    response =  await forward_service(
        service_url=PRODUCT_SERVICE_URL,
        service_method="POST",
        endpoint="/products",
        payload=product_data.model_dump()
    )
    return response

@router.get("/{product_id}")
async def forward_read_product(product_id:int):
    """Forward a request to retrieve a specific product by ID."""
    response =  await forward_service(
        service_url=PRODUCT_SERVICE_URL,
        service_method="GET",
        endpoint=f"/products/{product_id}",
        payload=None
    )
    return response

@router.patch("/{product_id}")
async def forward_update_product(product_id:int,product_data:ProductUpdate):
    """Forward a request to update an existing product."""
    response =  await forward_service(
        service_url=PRODUCT_SERVICE_URL,
        service_method="PATCH",
        endpoint=f"/products/{product_id}",
        payload=product_data.model_dump(exclude_unset=True)
    )

    return response

@router.delete("/{product_id}")
async def forward_delete_product(product_id:int):
    """Forward a request to delete an existing product."""
    response =  await forward_service(
        service_url=PRODUCT_SERVICE_URL,
        service_method="DELETE",
        endpoint=f"/products/{product_id}",
        payload=None,
    )
    return response
