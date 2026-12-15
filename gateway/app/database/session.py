from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text

from app.config import settings

engine = create_async_engine(
    settings.database_url,
    pool_pre_ping=True,
    echo=False
)


async def check_database_connection():
    async with engine.connect() as connection:
        await connection.execute(text('SELECT 1'))
        
    return True

async def close_database_connection():
    await engine.dispose()