
from contextlib import asynccontextmanager
from decimal import Decimal

import httpx

from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlalchemy.exc import SQLAlchemyError

from app.config import settings
from app.database import Base, engine, get_db
from app.models import Order, OrderItem, OrderStatus
from app.schemas import (
    OrderCreate,
    OrderResponse,
    OrderStatusUpdate
)


@asynccontextmanager
async def lifespan(app: FastAPI):

    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    yield

    await engine.dispose()


app = FastAPI(
    title="GateFlow Order Service",
    version="1.0.0",
    lifespan=lifespan
)


# -------------------------
# ROOT AND HEALTH
# -------------------------

@app.get("/")
async def root():
    return {
        "service": "Order Service",
        "status": "running"
    }


@app.get("/health")
async def health(db: AsyncSession = Depends(get_db)):

    await db.execute(text("SELECT 1"))

    return {
        "status": "healthy",
        "service": "order-service",
        "database": "connected"
    }


# -------------------------
# CREATE ORDER
# -------------------------

@app.post(
    "/orders",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_order(
    order_data: OrderCreate,
    db: AsyncSession = Depends(get_db)
):

    # Avoid duplicate product lines in one order.
    product_ids = [
        item.product_id for item in order_data.items
    ]

    if len(product_ids) != len(set(product_ids)):
        raise HTTPException(
            status_code=422,
            detail="A product can appear only once per order"
        )

    # Validate customer and products using their APIs.
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:

            user_response = await client.get(
                f"{settings.user_service_url}/users/{order_data.user_id}"
            )

            if user_response.status_code == 404:
                raise HTTPException(
                    status_code=404,
                    detail="User does not exist"
                )

            user_response.raise_for_status()

            validated_products = []

            for item in order_data.items:

                product_response = await client.get(
                    f"{settings.product_service_url}/products/{item.product_id}"
                )

                if product_response.status_code == 404:
                    raise HTTPException(
                        status_code=404,
                        detail=f"Product {item.product_id} does not exist"
                    )

                product_response.raise_for_status()

                product = product_response.json()

                if product["stock"] < item.quantity:
                    raise HTTPException(
                        status_code=409,
                        detail=(
                            f"Insufficient stock for "
                            f"{product['name']}"
                        )
                    )

                validated_products.append({
                    "product_id": product["id"],
                    "product_name": product["name"],
                    "unit_price": Decimal(str(product["price"])),
                    "quantity": item.quantity
                })

    except HTTPException:
        raise

    except httpx.HTTPStatusError as exc:
        raise HTTPException(
            status_code=502,
            detail="A dependent service returned an unexpected response"
        ) from exc

    except httpx.RequestError as exc:
        raise HTTPException(
            status_code=503,
            detail="User or Product Service is unavailable"
        ) from exc

    # Calculate the order total using Decimal.
    total_amount = Decimal("0.00")

    order_items = []

    for product in validated_products:

        subtotal = (
            product["unit_price"] * product["quantity"]
        )

        total_amount += subtotal

        order_items.append(
            OrderItem(
                product_id=product["product_id"],
                product_name=product["product_name"],
                unit_price=product["unit_price"],
                quantity=product["quantity"],
                subtotal=subtotal
            )
        )

    # Create the order and its items in one transaction.
    order = Order(
        user_id=order_data.user_id,
        status=OrderStatus.PENDING,
        total_amount=total_amount,
        items=order_items
    )

    try:
        db.add(order)
        await db.commit()

    except SQLAlchemyError as exc:
        await db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Could not save the order"
        ) from exc

    # Load the generated ID and related items.
    result = await db.execute(
        select(Order)
        .options(selectinload(Order.items))
        .where(Order.id == order.id)
    )

    return result.scalar_one()


# -------------------------
# GET ALL ORDERS
# -------------------------

@app.get(
    "/orders",
    response_model=list[OrderResponse]
)
async def get_orders(
    db: AsyncSession = Depends(get_db)
):

    result = await db.execute(
        select(Order)
        .options(selectinload(Order.items))
        .order_by(Order.created_at.desc())
    )

    return result.scalars().all()


# -------------------------
# GET ORDER BY ID
# -------------------------

@app.get(
    "/orders/{order_id}",
    response_model=OrderResponse
)
async def get_order(
    order_id: int,
    db: AsyncSession = Depends(get_db)
):

    result = await db.execute(
        select(Order)
        .options(selectinload(Order.items))
        .where(Order.id == order_id)
    )

    order = result.scalar_one_or_none()

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    return order


# -------------------------
# UPDATE ORDER STATUS
# -------------------------

@app.patch(
    "/orders/{order_id}/status",
    response_model=OrderResponse
)
async def update_order_status(
    order_id: int,
    status_data: OrderStatusUpdate,
    db: AsyncSession = Depends(get_db)
):

    result = await db.execute(
        select(Order)
        .options(selectinload(Order.items))
        .where(Order.id == order_id)
    )

    order = result.scalar_one_or_none()

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    allowed_transitions = {
        OrderStatus.PENDING: {
            OrderStatus.CONFIRMED,
            OrderStatus.CANCELLED
        },
        OrderStatus.CONFIRMED: {
            OrderStatus.CANCELLED
        },
        OrderStatus.CANCELLED: set()
    }

    if status_data.status not in allowed_transitions[order.status]:
        raise HTTPException(
            status_code=409,
            detail=(
                f"Cannot change order status from "
                f"{order.status.value} to "
                f"{status_data.status.value}"
            )
        )

    order.status = status_data.status

    await db.commit()
    await db.refresh(order)

    return order


# -------------------------
# DELETE ORDER
# -------------------------

@app.delete("/orders/{order_id}")
async def delete_order(
    order_id: int,
    db: AsyncSession = Depends(get_db)
):

    result = await db.execute(
        select(Order).where(Order.id == order_id)
    )

    order = result.scalar_one_or_none()

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    if order.status != OrderStatus.PENDING:
        raise HTTPException(
            status_code=409,
            detail="Only pending orders can be deleted"
        )

    await db.delete(order)
    await db.commit()

    return {
        "message": "Order deleted successfully"
    }
