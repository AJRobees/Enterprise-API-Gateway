"""
Enterprise API Gateway application.

Provides a single entry point for client requests and
registers the available microservice routers.
"""

from fastapi import FastAPI

from .gateway.routes import users,orders,products

app = FastAPI(
    title= "Enterprise API Gateway",
    version="0.1.0"
)

app.include_router(users.router)
app.include_router(products.router)
app.include_router(orders.router)

@app.get(path="/health")
async def health_check():
    """Return the health status of the Enterprise API Gateway."""
    return {"Endpoint":"Gateway","status":"Healthy"}