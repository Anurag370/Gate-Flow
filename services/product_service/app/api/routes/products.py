
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status
)

from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas import (
    ProductCreate,
    ProductUpdate,
    ProductResponse
)

from app.services.product_service import (
    ProductService,
    ProductNotFoundError,
    InvalidProductUpdateError
)


router = APIRouter(
    prefix="/products",
    tags=["Products"]
)


@router.post(
    "",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_product(
    product_data: ProductCreate,
    db: AsyncSession = Depends(get_db)
):

    service = ProductService(db)

    return await service.create_product(product_data)


@router.get(
    "",
    response_model=list[ProductResponse]
)
async def get_products(
    db: AsyncSession = Depends(get_db)
):

    service = ProductService(db)

    return await service.get_products()


@router.get(
    "/{product_id}",
    response_model=ProductResponse
)
async def get_product(
    product_id: int,
    db: AsyncSession = Depends(get_db)
):

    service = ProductService(db)

    try:
        return await service.get_product(product_id)

    except ProductNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc)
        ) from exc


@router.patch(
    "/{product_id}",
    response_model=ProductResponse
)
async def update_product(
    product_id: int,
    product_data: ProductUpdate,
    db: AsyncSession = Depends(get_db)
):

    service = ProductService(db)

    try:
        return await service.update_product(
            product_id,
            product_data
        )

    except ProductNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc)
        ) from exc

    except InvalidProductUpdateError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc)
        ) from exc


@router.delete("/{product_id}")
async def delete_product(
    product_id: int,
    db: AsyncSession = Depends(get_db)
):

    service = ProductService(db)

    try:
        await service.delete_product(product_id)

        return {
            "message": "Product deleted successfully"
        }

    except ProductNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc)
        ) from exc
