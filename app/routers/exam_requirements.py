import uuid

from fastapi import APIRouter, Depends, HTTPException, status

from app.abstractions.errors import ProgramNotFoundError
from app.schemas.exam_requirement import ExamRequirementOut
from app.services.exam_requirement_service import ExamRequirementService
from app.use_cases.exam_requirements import get_exam_requirement_service

router = APIRouter()


@router.get(
    "/programs/{program_id}/exam-requirements",
    response_model=list[ExamRequirementOut],
)
async def list_exam_requirements(
    program_id: uuid.UUID,
    service: ExamRequirementService = Depends(get_exam_requirement_service),
) -> list[ExamRequirementOut]:
    try:
        requirements = await service.list_published(program_id)
    except ProgramNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    return [ExamRequirementOut.model_validate(item) for item in requirements]
