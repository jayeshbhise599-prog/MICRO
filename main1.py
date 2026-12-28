import os
import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="Order Service")

PRODUCT_SERVICE_URL = os.getenv("PRODUCT_SERVICE_URL", "http://127.0.0.1:8001")
INVENTORY_SERVICE_URL = os.getenv("INVENTORY_SERVICE_URL", "http://127.0.0.1:8002")

class OrderRequest(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)

@app.get("/")
def home():
    return {"service": "Order Service", "status": "running"}

@app.post("/orders")
async def create_order(order: OrderRequest):
    timeout = httpx.Timeout(5.0)

    async with httpx.AsyncClient(timeout=timeout) as client:
        # 1. Ask Product Service for product details
        try:
            product_response = await client.get(
                f"{PRODUCT_SERVICE_URL}/products/{order.product_id}"
            )
        except httpx.RequestError:
            raise HTTPException(status_code=503, detail="Product Service is unavailable")

        if product_response.status_code == 404:
            raise HTTPException(status_code=404, detail="Product does not exist")
        product_response.raise_for_status()
        product = product_response.json()

        # 2. Ask Inventory Service to reserve the requested quantity
        try:
            stock_response = await client.post(
                f"{INVENTORY_SERVICE_URL}/inventory/{order.product_id}/reserve",
                json={"quantity": order.quantity},
            )
        except httpx.RequestError:
            raise HTTPException(status_code=503, detail="Inventory Service is unavailable")

        if stock_response.status_code == 409:
            raise HTTPException(status_code=409, detail="Not enough stock")
        if stock_response.status_code == 400:
            raise HTTPException(status_code=400, detail="Invalid quantity")
        stock_response.raise_for_status()
        reservation = stock_response.json()

    # 3. Return the order result
    return {
        "message": "Order created successfully",
        "order": {
            "product": product,
            "quantity": order.quantity,
            "total_price": product["price"] * order.quantity,
            "stock_reservation": reservation,
        },
    }
