from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas import UserCreate, UserResponse
from app.services.user_service import UserService, DuplicationEmailError

router = APIRouter(
    prefix="/users",
    tags=['Users']
)

@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)

async def create_user(user_data:UserCreate, db:AsyncSession= Depends(get_db)):
    
    service = UserService(db)
    
    try:
        return await service.create_user(user_data)
    
    except DuplicationEmailError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc)
        ) from exc
        
        
@router.get("", response_model=list[UserResponse])
async def get_users(db:AsyncSession = Depends(get_db)):
    service = UserService(db)
    
    return await service.get_users()


@router.get("/{user_id}", response_model=UserResponse)
async def get_user( user_id:int, db:AsyncSession = Depends(get_db)):
    
    service = UserService(db)
    
    user = await service.get_user(user_id)
    
    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )
        
    return user