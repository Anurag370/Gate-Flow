
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from sqlalchemy import text

from app.database import engine
from app.api.routes.products import router as products_router


@asynccontextmanager
async def lifespan(app: FastAPI):

    yield

    await engine.dispose()


app = FastAPI(
    title="GateFlow Product Service",
    version="1.0.0",
    lifespan=lifespan
)


app.include_router(products_router)


@app.get("/")
async def root():

    return {
        "service": "Product Service",
        "status": "running"
    }


@app.get("/health")
async def health():

    try:
        async with engine.connect() as connection:
            await connection.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "service": "product-service",
            "database": "connected"
        }

    except Exception:

        return JSONResponse(
            status_code=503,
            content={
                "status": "unhealthy",
                "service": "product-service",
                "database": "disconnected"
            }
        )
