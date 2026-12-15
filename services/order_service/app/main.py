
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(
    title="GateFlow Order Service",
    version="1.0.0"
)

orders = [
    {"id": 1, "user_id": 1, "product_id": 2, "quantity": 1}
]


class OrderCreate(BaseModel):
    user_id: int
    product_id: int
    quantity: int = Field(gt=0)


@app.get("/")
async def root():
    return {"service": "Order Service", "status": "running"}


@app.get("/health")
async def health():
    return {"status": "healthy", "service": "order-service"}


@app.get("/orders")
async def get_orders():
    return {"orders": orders}


@app.get("/orders/{order_id}")
async def get_order(order_id: int):
    for order in orders:
        if order["id"] == order_id:
            return order

    raise HTTPException(
        status_code=404,
        detail="Order not found"
    )


@app.post("/orders", status_code=201)
async def create_order(order: OrderCreate):
    new_order = {
        "id": len(orders) + 1,
        **order.model_dump()
    }

    orders.append(new_order)

    return {
        "message": "Order created successfully",
        "order": new_order
    }
