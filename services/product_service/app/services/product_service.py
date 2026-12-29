from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import SQLAlchemyError

from app.models import Product
from app.repositories.product_repository import ProductRepository
from app.schemas import ProductCreate, ProductUpdate


class ProductNotFoundError(Exception):
    pass


class InvalidProductUpdateError(Exception):
    pass


class ProductService:

    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = ProductRepository(db)

    async def create_product(self, product_data: ProductCreate):

        product = Product(
            **product_data.model_dump()
        )

        self.repository.add(product)

        try:
            await self.db.commit()
            await self.db.refresh(product)

        except SQLAlchemyError:
            await self.db.rollback()
            raise

        return product

    async def get_product(self, product_id: int):

        product = await self.repository.get_by_id(product_id)

        if product is None:
            raise ProductNotFoundError("Product not found")

        return product

    async def get_products(self):

        return await self.repository.get_all()

    async def update_product(
        self,
        product_id: int,
        product_data: ProductUpdate
    ):

        product = await self.repository.get_by_id(product_id)

        if product is None:
            raise ProductNotFoundError("Product not found")

        updates = product_data.model_dump(
            exclude_unset=True
        )

        for field in ("name", "price", "stock"):
            if field in updates and updates[field] is None:
                raise InvalidProductUpdateError(
                    f"{field} cannot be null"
                )

        for field, value in updates.items():
            setattr(product, field, value)

        try:
            await self.db.commit()
            await self.db.refresh(product)

        except SQLAlchemyError:
            await self.db.rollback()
            raise

        return product

    async def delete_product(self, product_id: int):

        product = await self.repository.get_by_id(product_id)

        if product is None:
            raise ProductNotFoundError("Product not found")

        try:
            await self.repository.delete(product)
            await self.db.commit()

        except SQLAlchemyError:
            await self.db.rollback()
            raise

        return True
