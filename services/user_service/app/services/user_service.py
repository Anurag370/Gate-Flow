from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from app.models import User
from app.repositories.user_repository import UserRepository
from app.schemas import UserCreate


class DuplicationEmailError(Exception):
    pass


class UserService:
    
    def __init__(self, db:AsyncSession):
        self.db = db
        self.repository = UserRepository(db)
        
        
    async def create_user(self, user_data:UserCreate):
        
        existing_user = await self.repository.get_by_email(user_data.email)
        
        if existing_user:
            raise DuplicationEmailError("Email already registered")
        
        user = User(name=user_data.name, email=user_data.email)
        
        self.repository.add(user)
        
        try:
            await self.db.commit()
            await self.db.refresh(user)
        except IntegrityError:
            await self.db.rollback()
            raise DuplicationEmailError("Email already registered")
        
        return user
    
    async def get_user(self, id:int):
        
        user = await self.repository.get_by_id(id)
        
        return user
    
    async def get_users(self):
        
        return await self.repository.get_all()  