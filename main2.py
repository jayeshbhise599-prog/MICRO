from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Inventory Service")

# Temporary in-memory stock
stock = {1: 5, 2: 20, 3: 10}

class StockRequest(BaseModel):
    quantity: int

@app.get("/")
def home():
    return {"service": "Inventory Service", "status": "running"}

@app.get("/inventory/{product_id}")
def get_stock(product_id: int):
    return {"product_id": product_id, "available_stock": stock.get(product_id, 0)}

@app.post("/inventory/{product_id}/reserve")
def reserve_stock(product_id: int, request: StockRequest):
    if request.quantity <= 0:
        raise HTTPException(status_code=400, detail="Quantity must be greater than zero")

    available = stock.get(product_id, 0)
    if available < request.quantity:
        raise HTTPException(status_code=409, detail="Insufficient stock")

    stock[product_id] = available - request.quantity
    return {
        "message": "Stock reserved",
        "product_id": product_id,
        "reserved_quantity": request.quantity,
        "remaining_stock": stock[product_id],
    }
