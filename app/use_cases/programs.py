from fastapi import Depends

from app.db.session import SessionDep
from app.repositories.cached_catalog import (
    CachedProgramRepository,
    CachedUniversityRepository,
)
from app.repositories.program_repository import ProgramRepository
from app.repositories.university_cache import RedisUniversityCache
from app.repositories.university_repository import UniversityRepository
from app.services.program_admin_service import ProgramAdminService
from app.services.program_service import ProgramService
from app.use_cases.universities import (
    get_cached_university_repository,
    get_university_cache,
    get_university_repository,
)


def get_program_repository(session: SessionDep) -> ProgramRepository:
    return ProgramRepository(session)


def get_program_service(
    universities: CachedUniversityRepository = Depends(
        get_cached_university_repository
    ),
    programs: ProgramRepository = Depends(get_program_repository),
    cache: RedisUniversityCache = Depends(get_university_cache),
) -> ProgramService:
    return ProgramService(
        universities=universities,
        programs=CachedProgramRepository(programs, cache),
        lookup=programs,
    )


def get_program_admin_service(
    universities: UniversityRepository = Depends(get_university_repository),
    programs: ProgramRepository = Depends(get_program_repository),
    cache: RedisUniversityCache = Depends(get_university_cache),
) -> ProgramAdminService:
    return ProgramAdminService(
        universities=universities, programs=programs, cache=cache
    )
