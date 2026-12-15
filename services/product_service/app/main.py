from fastapi import FastAPI, HTTPException

app = FastAPI(
    title="GateFlow Product Service",
    version="1.0.0"
)

products = [
    {"id": 1, "name": "Keyboard", "price": 1200, "stock": 10},
    {"id": 2, "name": "Mouse", "price": 600, "stock": 25},
    {"id": 3, "name": "Monitor", "price": 8500, "stock": 5},
]


@app.get("/")
async def root():
    return {"service": "Product Service", "status": "running"}


@app.get("/health")
async def health():
    return {"status": "healthy", "service": "product-service"}


@app.get("/products")
async def get_products():
    return {"products": products}


@app.get("/products/{product_id}")
async def get_product(product_id: int):
    for product in products:
        if product["id"] == product_id:
            return product

    raise HTTPException(
        status_code=404,
        detail="Product not found"
    )
