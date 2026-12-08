from fastapi import Depends

from app.db.session import SessionDep
from app.repositories.university_repository import UniversityRepository
from app.services.university_admin_service import UniversityAdminService
from app.services.university_service import UniversityService


def get_university_repository(session: SessionDep) -> UniversityRepository:
    return UniversityRepository(session)


def get_university_service(
    universities: UniversityRepository = Depends(get_university_repository),
) -> UniversityService:
    return UniversityService(universities=universities)


def get_university_admin_service(
    universities: UniversityRepository = Depends(get_university_repository),
) -> UniversityAdminService:
    return UniversityAdminService(universities=universities)
