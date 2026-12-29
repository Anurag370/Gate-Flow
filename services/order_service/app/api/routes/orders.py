
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status
)

from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas import (
    OrderCreate,
    OrderResponse,
    OrderStatusUpdate
)

from app.services.order_service import (
    OrderService,
    OrderNotFoundError,
    UserNotFoundError,
    ProductNotFoundError,
    InsufficientStockError,
    DuplicateOrderProductError,
    InvalidOrderTransitionError,
    UpstreamServiceError,
    OrderPersistenceError
)


router = APIRouter(
    prefix="/orders",
    tags=["Orders"]
)


@router.post(
    "",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_order(
    order_data: OrderCreate,
    db: AsyncSession = Depends(get_db)
):

    service = OrderService(db)

    try:
        return await service.create_order(order_data)

    except UserNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc)
        ) from exc

    except ProductNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc)
        ) from exc

    except InsufficientStockError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc)
        ) from exc

    except DuplicateOrderProductError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc)
        ) from exc

    except UpstreamServiceError as exc:
        raise HTTPException(
            status_code=503,
            detail=str(exc)
        ) from exc

    except OrderPersistenceError as exc:
        raise HTTPException(
            status_code=500,
            detail=str(exc)
        ) from exc


@router.get(
    "",
    response_model=list[OrderResponse]
)
async def get_orders(
    db: AsyncSession = Depends(get_db)
):

    service = OrderService(db)

    return await service.get_orders()


@router.get(
    "/{order_id}",
    response_model=OrderResponse
)
async def get_order(
    order_id: int,
    db: AsyncSession = Depends(get_db)
):

    service = OrderService(db)

    try:
        return await service.get_order(order_id)

    except OrderNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc)
        ) from exc


@router.patch(
    "/{order_id}/status",
    response_model=OrderResponse
)
async def update_order_status(
    order_id: int,
    status_data: OrderStatusUpdate,
    db: AsyncSession = Depends(get_db)
):

    service = OrderService(db)

    try:
        return await service.update_order_status(
            order_id,
            status_data.status
        )

    except OrderNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc)
        ) from exc

    except InvalidOrderTransitionError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc)
        ) from exc

    except OrderPersistenceError as exc:
        raise HTTPException(
            status_code=500,
            detail=str(exc)
        ) from exc


@router.delete("/{order_id}")
async def delete_order(
    order_id: int,
    db: AsyncSession = Depends(get_db)
):

    service = OrderService(db)

    try:
        await service.delete_order(order_id)

        return {
            "message": "Order deleted successfully"
        }

    except OrderNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc)
        ) from exc

    except InvalidOrderTransitionError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc)
        ) from exc

    except OrderPersistenceError as exc:
        raise HTTPException(
            status_code=500,
            detail=str(exc)
        ) from exc
