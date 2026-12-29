from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Product


class ProductRepository:
    
    def __init__(self, db:AsyncSession):
        self.db = db
        
    async def get_by_id(self, product_id:int):
        result = await self.db.execute(
            select(Product).where(Product.id == product_id)
        )
        
        return result.scalar_one_or_none()
    
    async def get_all(self):
        result = await self.db.execute(
            select(Product).order_by(Product.id)
        )
        
        return result.scalars().all()
    
    def add(self, product:Product):
        self.db.add(product)
        
    async def delete(self, product:Product):
        await self.db.delete(product)