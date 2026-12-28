from fastapi import FastAPI, HTTPException

app = FastAPI(title="Product Service")

# Temporary in-memory data (no database)
products = {
    1: {"id": 1, "name": "Laptop", "price": 55000},
    2: {"id": 2, "name": "Mouse", "price": 500},
    3: {"id": 3, "name": "Keyboard", "price": 1200},
}

@app.get("/")
def home():
    return {"service": "Product Service", "status": "running"}

@app.get("/products/{product_id}")
def get_product(product_id: int):
    product = products.get(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

@app.get("/products")
def list_products():
    return list(products.values())
