from fastapi import Depends

from app.db.session import SessionDep
from app.repositories.deadline_repository import DeadlineRepository
from app.repositories.program_repository import ProgramRepository
from app.services.deadline_admin_service import DeadlineAdminService
from app.services.deadline_service import DeadlineService
from app.use_cases.programs import get_program_repository


def get_deadline_repository(session: SessionDep) -> DeadlineRepository:
    return DeadlineRepository(session)


def get_deadline_service(
    programs: ProgramRepository = Depends(get_program_repository),
    deadlines: DeadlineRepository = Depends(get_deadline_repository),
) -> DeadlineService:
    return DeadlineService(programs=programs, deadlines=deadlines)


def get_deadline_admin_service(
    programs: ProgramRepository = Depends(get_program_repository),
    deadlines: DeadlineRepository = Depends(get_deadline_repository),
) -> DeadlineAdminService:
    return DeadlineAdminService(programs=programs, deadlines=deadlines)
