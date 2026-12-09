from fastapi import Depends

from app.db.session import SessionDep
from app.repositories.program_repository import ProgramRepository
from app.repositories.scholarship_repository import ScholarshipRepository
from app.services.scholarship_admin_service import ScholarshipAdminService
from app.services.scholarship_service import ScholarshipService
from app.use_cases.programs import get_program_repository


def get_scholarship_repository(session: SessionDep) -> ScholarshipRepository:
    return ScholarshipRepository(session)


def get_scholarship_service(
    programs: ProgramRepository = Depends(get_program_repository),
    scholarships: ScholarshipRepository = Depends(get_scholarship_repository),
) -> ScholarshipService:
    return ScholarshipService(programs=programs, scholarships=scholarships)


def get_scholarship_admin_service(
    programs: ProgramRepository = Depends(get_program_repository),
    scholarships: ScholarshipRepository = Depends(get_scholarship_repository),
) -> ScholarshipAdminService:
    return ScholarshipAdminService(programs=programs, scholarships=scholarships)
