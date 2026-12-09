from fastapi import Depends

from app.db.session import SessionDep
from app.repositories.exam_requirement_repository import ExamRequirementRepository
from app.repositories.program_repository import ProgramRepository
from app.services.exam_requirement_admin_service import ExamRequirementAdminService
from app.services.exam_requirement_service import ExamRequirementService
from app.use_cases.programs import get_program_repository


def get_exam_requirement_repository(session: SessionDep) -> ExamRequirementRepository:
    return ExamRequirementRepository(session)


def get_exam_requirement_service(
    programs: ProgramRepository = Depends(get_program_repository),
    requirements: ExamRequirementRepository = Depends(get_exam_requirement_repository),
) -> ExamRequirementService:
    return ExamRequirementService(programs=programs, requirements=requirements)


def get_exam_requirement_admin_service(
    programs: ProgramRepository = Depends(get_program_repository),
    requirements: ExamRequirementRepository = Depends(get_exam_requirement_repository),
) -> ExamRequirementAdminService:
    return ExamRequirementAdminService(programs=programs, requirements=requirements)
