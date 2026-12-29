
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Order


class OrderRepository:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, order_id: int):

        result = await self.db.execute(
            select(Order)
            .options(selectinload(Order.items))
            .where(Order.id == order_id)
        )

        return result.scalar_one_or_none()

    async def get_all(self):

        result = await self.db.execute(
            select(Order)
            .options(selectinload(Order.items))
            .order_by(Order.created_at.desc())
        )

        return result.scalars().all()

    def add(self, order: Order):

        self.db.add(order)

    async def delete(self, order: Order):

        await self.db.delete(order)
