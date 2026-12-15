from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app.config import settings
from app.database.session import check_database_connection, close_database_connection
from app.core.redis import check_redis_connection, close_redis_connection

@asynccontextmanager
async def lifespan(app:FastAPI):
    
    print("Starting GateFlow...")
    
    yield
    
    print("Shutting down GateFlow...")
    
    await close_redis_connection()
    await close_database_connection()
    
    
app = FastAPI(
    title=settings.app_name,
    description="A custom API Gateway by Anurag370",
    version="0.1.0",
    lifespan=lifespan
)

@app.get("/")
async def root():
    return {
        "application":"GateFlow",
        "message":"API Gateway is running",
        "version":"0.1.0"
    }
    
    
@app.get("/health")
async def health_check():
    
    database_status = "healthy"
    redis_status = "healthy"
    
    try:
        await check_database_connection()
        
    except Exception:
        database_status = "unhealthy"
    
    try:
        await check_redis_connection()
        
    except Exception:
        redis_status = "unhealthy"
    
    overall_status = ("healthy" if database_status == "healthy" and redis_status == "healthy" else "unhealthy")
    
    response = {
        'status':overall_status,
        'service':{
            "database":database_status,
            "redis":redis_status
        }
    }
    
    status_code = 200 if overall_status == "healthy" else 503
    
    return JSONResponse(
        content=response,
        status_code=status_code
    )