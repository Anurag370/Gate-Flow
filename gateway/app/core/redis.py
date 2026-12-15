from redis.asyncio import Redis
from app.config import settings


redis_client = Redis.from_url(
    settings.redis_url,
    decode_responses=True
)


async def check_redis_connection():
    return await redis_client.ping()

async def close_redis_connection():
    await redis_client.aclose()