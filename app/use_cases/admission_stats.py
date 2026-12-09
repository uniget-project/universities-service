from fastapi import Depends

from app.db.session import SessionDep
from app.repositories.admission_stat_repository import AdmissionStatRepository
from app.repositories.program_repository import ProgramRepository
from app.services.admission_stat_admin_service import AdmissionStatAdminService
from app.services.admission_stat_service import AdmissionStatService
from app.use_cases.programs import get_program_repository


def get_admission_stat_repository(session: SessionDep) -> AdmissionStatRepository:
    return AdmissionStatRepository(session)


def get_admission_stat_service(
    programs: ProgramRepository = Depends(get_program_repository),
    stats: AdmissionStatRepository = Depends(get_admission_stat_repository),
) -> AdmissionStatService:
    return AdmissionStatService(programs=programs, stats=stats)


def get_admission_stat_admin_service(
    programs: ProgramRepository = Depends(get_program_repository),
    stats: AdmissionStatRepository = Depends(get_admission_stat_repository),
) -> AdmissionStatAdminService:
    return AdmissionStatAdminService(programs=programs, stats=stats)
