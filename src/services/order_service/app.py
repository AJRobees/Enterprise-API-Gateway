from fastapi import FastAPI

app = FastAPI(
    title="Order Service",
    version="0.1.0"
    )

@app.get(path="/health")
async def order_health():
    return {"service" : "order-service","status":"healthy"}
