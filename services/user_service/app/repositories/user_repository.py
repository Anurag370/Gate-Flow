from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import User


class UserRepository:
    def __init__(self, db:AsyncSession):
        self.db = db
        
    async def get_by_id(self, user_id:int):
        result = await self.db.execute(
            select(User).where(User.id == user_id)
        )
        
        return result.scalar_one_or_none()
    
    async def get_by_email(self, email:str):
        result = await self.db.execute(
            select(User).where(User.email == email)
        )
        
        return result.scalar_one_or_none()
    
    async def get_all(self):
        result = await self.db.execute(
            select(User).order_by(User.id)
        )
        
        return result.scalars().all()
    
    def add(self, user:User):
        self.db.add(user)
        