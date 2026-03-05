import json
import redis.asyncio as redis
from typing import Optional, Any
from app.core.config import settings


class CacheService:
    def __init__(self):
        self.redis_client = None
        self.ttl = settings.CACHE_TTL

    async def init_cache(self):
        """Открывает Redis connection"""
        self.redis_client = await redis.from_url(
            f"redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}/{settings.REDIS_DB}",
            decode_responses=True
        )

    async def close_cache(self):
        """Закрывает Redis connection"""
        if self.redis_client:
            await self.redis_client.close()

    async def get(self, key: str) -> Optional[Any]:
        """Получить значение из кэша"""
        if not self.redis_client:
            return None
        value = await self.redis_client.get(key)
        return json.loads(value) if value else None

    async def set(self, key: str, value: Any, ttl: Optional[int] = None):
        """Положить значение в кэш с TTL"""
        if not self.redis_client:
            return
        await self.redis_client.setex(
            key,
            ttl or self.ttl,
            json.dumps(value, default=str)
        )

    async def delete(self, key: str):
        """Удалить значение из кэша по ключу"""
        if not self.redis_client:
            return
        await self.redis_client.delete(key)

    async def delete_pattern(self, pattern: str):
        """Удалить ключи по паттерну"""
        if not self.redis_client:
            return
        keys = await self.redis_client.keys(pattern)
        if keys:
            await self.redis_client.delete(*keys)


cache_service = CacheService()
