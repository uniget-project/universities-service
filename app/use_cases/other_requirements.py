from fastapi import Depends

from app.db.session import SessionDep
from app.repositories.other_requirement_repository import OtherRequirementRepository
from app.repositories.program_repository import ProgramRepository
from app.services.other_requirement_admin_service import OtherRequirementAdminService
from app.services.other_requirement_service import OtherRequirementService
from app.use_cases.programs import get_program_repository


def get_other_requirement_repository(session: SessionDep) -> OtherRequirementRepository:
    return OtherRequirementRepository(session)


def get_other_requirement_service(
    programs: ProgramRepository = Depends(get_program_repository),
    requirements: OtherRequirementRepository = Depends(get_other_requirement_repository),
) -> OtherRequirementService:
    return OtherRequirementService(programs=programs, requirements=requirements)


def get_other_requirement_admin_service(
    programs: ProgramRepository = Depends(get_program_repository),
    requirements: OtherRequirementRepository = Depends(get_other_requirement_repository),
) -> OtherRequirementAdminService:
    return OtherRequirementAdminService(programs=programs, requirements=requirements)
