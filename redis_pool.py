# redis_pool.py
from typing import Optional

import redis.asyncio as redis
from loguru import logger

_redis_client: Optional[redis.Redis] = None


async def init_redis(dsn: str):
    global _redis_client
    _redis_client = redis.from_url(dsn, encoding="utf-8", decode_responses=True, socket_timeout=5)
    pong = await _redis_client.ping()
    logger.info(f"✅ Redis подключен (pong={pong}) dsn={dsn}")


def get_redis() -> redis.Redis:
    if _redis_client is None:
        raise RuntimeError("Redis не инициализирован")
    return _redis_client


async def close_redis():
    global _redis_client
    if _redis_client is not None:
        await _redis_client.close()
        _redis_client = None
        logger.info("🧹 Redis соединение закрыто")
