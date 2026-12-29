
from decimal import Decimal

import httpx

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import SQLAlchemyError

from app.config import settings
from app.models import Order, OrderItem, OrderStatus
from app.schemas import OrderCreate
from app.repositories.order_repository import OrderRepository



class OrderNotFoundError(Exception):
    pass


class UserNotFoundError(Exception):
    pass


class ProductNotFoundError(Exception):
    pass


class InsufficientStockError(Exception):
    pass


class DuplicateOrderProductError(Exception):
    pass


class InvalidOrderTransitionError(Exception):
    pass


class UpstreamServiceError(Exception):
    pass


class OrderPersistenceError(Exception):
    pass


class OrderService:

    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = OrderRepository(db)


    async def validate_order_data(self, order_data: OrderCreate):

        product_ids = [
            item.product_id for item in order_data.items
        ]

        if len(product_ids) != len(set(product_ids)):
            raise DuplicateOrderProductError(
                "A product can appear only once per order"
            )

        validated_products = []

        try:
            async with httpx.AsyncClient(timeout=5.0) as client:

                user_response = await client.get(
                    f"{settings.user_service_url}/users/{order_data.user_id}"
                )

                if user_response.status_code == 404:
                    raise UserNotFoundError(
                        "User does not exist"
                    )

                user_response.raise_for_status()

                for item in order_data.items:

                    product_response = await client.get(
                        f"{settings.product_service_url}/products/{item.product_id}"
                    )

                    if product_response.status_code == 404:
                        raise ProductNotFoundError(
                            f"Product {item.product_id} does not exist"
                        )

                    product_response.raise_for_status()

                    product = product_response.json()

                    if product["stock"] < item.quantity:
                        raise InsufficientStockError(
                            f"Insufficient stock for {product['name']}"
                        )

                    validated_products.append({
                        "product_id": product["id"],
                        "product_name": product["name"],
                        "unit_price": Decimal(
                            str(product["price"])
                        ),
                        "quantity": item.quantity
                    })

        except (
            UserNotFoundError,
            ProductNotFoundError,
            InsufficientStockError
        ):
            raise

        except (
            httpx.HTTPError,
            KeyError,
            TypeError,
            ValueError
        ) as exc:
            raise UpstreamServiceError(
                "Could not validate user or product information"
            ) from exc

        return validated_products


    async def create_order(self, order_data: OrderCreate):

        validated_products = await self.validate_order_data(
            order_data
        )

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

        order = Order(
            user_id=order_data.user_id,
            status=OrderStatus.PENDING,
            total_amount=total_amount,
            items=order_items
        )

        try:
            self.repository.add(order)

            await self.db.commit()

        except SQLAlchemyError as exc:
            await self.db.rollback()

            raise OrderPersistenceError(
                "Could not save the order"
            ) from exc

        return await self.repository.get_by_id(order.id)


    async def get_orders(self):

        return await self.repository.get_all()


    async def get_order(self, order_id: int):

        order = await self.repository.get_by_id(order_id)

        if order is None:
            raise OrderNotFoundError(
                "Order not found"
            )

        return order


    async def update_order_status(
        self,
        order_id: int,
        new_status: OrderStatus
    ):

        order = await self.repository.get_by_id(order_id)

        if order is None:
            raise OrderNotFoundError(
                "Order not found"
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

        if new_status not in allowed_transitions[order.status]:
            raise InvalidOrderTransitionError(
                f"Cannot change order status from "
                f"{order.status.value} to {new_status.value}"
            )

        order.status = new_status

        try:
            await self.db.commit()

        except SQLAlchemyError as exc:
            await self.db.rollback()

            raise OrderPersistenceError(
                "Could not update order status"
            ) from exc

        return await self.repository.get_by_id(order_id)


    async def delete_order(self, order_id: int):

        order = await self.repository.get_by_id(order_id)

        if order is None:
            raise OrderNotFoundError(
                "Order not found"
            )

        if order.status != OrderStatus.PENDING:
            raise InvalidOrderTransitionError(
                "Only pending orders can be deleted"
            )

        try:
            await self.repository.delete(order)
            await self.db.commit()

        except SQLAlchemyError as exc:
            await self.db.rollback()

            raise OrderPersistenceError(
                "Could not delete order"
            ) from exc
