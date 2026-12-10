import logging
import uuid

from redis.asyncio import Redis
from redis.exceptions import RedisError

logger = logging.getLogger(__name__)


class RedisUniversityCache:
    def __init__(self, redis: Redis, ttl: int) -> None:
        self._r = redis
        self._ttl = ttl

    async def get(self, university_id: uuid.UUID, view: str) -> str | None:
        try:
            return await self._r.hget(self._key(university_id), view)
        except RedisError:
            return None

    async def put(self, university_id: uuid.UUID, view: str, value: str) -> None:
        key = self._key(university_id)
        try:
            async with self._r.pipeline() as pipe:
                pipe.hset(key, view, value)
                pipe.expire(key, self._ttl, nx=True)
                await pipe.execute()
        except RedisError:
            pass

    async def drop(self, university_id: uuid.UUID) -> None:
        try:
            await self._r.delete(self._key(university_id))
        except RedisError:
            logger.warning("cache drop failed for university %s", university_id)

    @staticmethod
    def _key(university_id: uuid.UUID) -> str:
        return f"universities:page:{university_id}"
