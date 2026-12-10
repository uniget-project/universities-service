from fastapi import Depends

from app.core.config import settings
from app.db.redis import CacheRedisDep
from app.db.session import SessionDep
from app.repositories.cached_catalog import CachedUniversityRepository
from app.repositories.university_cache import RedisUniversityCache
from app.repositories.university_repository import UniversityRepository
from app.services.university_admin_service import UniversityAdminService
from app.services.university_service import UniversityService


def get_university_repository(session: SessionDep) -> UniversityRepository:
    return UniversityRepository(session)


def get_university_cache(redis: CacheRedisDep) -> RedisUniversityCache:
    return RedisUniversityCache(redis, settings.CACHE_TTL_SECONDS)


def get_cached_university_repository(
    universities: UniversityRepository = Depends(get_university_repository),
    cache: RedisUniversityCache = Depends(get_university_cache),
) -> CachedUniversityRepository:
    return CachedUniversityRepository(universities, cache)


def get_university_service(
    universities: CachedUniversityRepository = Depends(
        get_cached_university_repository
    ),
) -> UniversityService:
    return UniversityService(universities=universities)


def get_university_admin_service(
    universities: UniversityRepository = Depends(get_university_repository),
    cache: RedisUniversityCache = Depends(get_university_cache),
) -> UniversityAdminService:
    return UniversityAdminService(universities=universities, cache=cache)
