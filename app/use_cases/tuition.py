from fastapi import Depends

from app.db.session import SessionDep
from app.repositories.program_repository import ProgramRepository
from app.repositories.tuition_repository import TuitionRepository
from app.services.tuition_admin_service import TuitionAdminService
from app.services.tuition_service import TuitionService
from app.use_cases.programs import get_program_repository


def get_tuition_repository(session: SessionDep) -> TuitionRepository:
    return TuitionRepository(session)


def get_tuition_service(
    programs: ProgramRepository = Depends(get_program_repository),
    tuition: TuitionRepository = Depends(get_tuition_repository),
) -> TuitionService:
    return TuitionService(programs=programs, tuition=tuition)


def get_tuition_admin_service(
    programs: ProgramRepository = Depends(get_program_repository),
    tuition: TuitionRepository = Depends(get_tuition_repository),
) -> TuitionAdminService:
    return TuitionAdminService(programs=programs, tuition=tuition)
