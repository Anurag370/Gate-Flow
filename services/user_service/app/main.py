from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import text

from app.database import engine
from app.api.routes.users import router as users_router


@asynccontextmanager
async def lifespan(app: FastAPI):

    yield

    await engine.dispose()


app = FastAPI(
    title="GateFlow User Service",
    version="1.0.0",
    lifespan=lifespan
)


app.include_router(users_router)


@app.get("/")
async def root():

    return {
        "service": "User Service",
        "status": "running"
    }


@app.get("/health")
async def health():

    try:
        async with engine.connect() as connection:
            await connection.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "service": "user-service",
            "database": "connected"
        }

    except Exception:

        from fastapi.responses import JSONResponse

        return JSONResponse(
            status_code=503,
            content={
                "status": "unhealthy",
                "service": "user-service",
                "database": "disconnected"
            }
        )
