import uuid

from fastapi import APIRouter, Depends, HTTPException, status

from app.abstractions.errors import (
    ExamRequirementExistsError,
    ExamRequirementNotFoundError,
    InvalidAltGroupError,
    InvalidScoreError,
    InvalidSubjectError,
    ProgramNotFoundError,
)
from app.core.security.deps import require_admin
from app.schemas.exam_requirement import (
    ExamRequirementCreate,
    ExamRequirementOut,
    ExamRequirementUpdate,
)
from app.services.exam_requirement_admin_service import ExamRequirementAdminService
from app.use_cases.exam_requirements import get_exam_requirement_admin_service

router = APIRouter(dependencies=[Depends(require_admin)])


@router.get(
    "/programs/{program_id}/exam-requirements",
    response_model=list[ExamRequirementOut],
)
async def list_exam_requirements(
    program_id: uuid.UUID,
    service: ExamRequirementAdminService = Depends(get_exam_requirement_admin_service),
) -> list[ExamRequirementOut]:
    try:
        requirements = await service.list_all(program_id)
    except ProgramNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    return [ExamRequirementOut.model_validate(item) for item in requirements]


@router.post(
    "/programs/{program_id}/exam-requirements",
    response_model=ExamRequirementOut,
    status_code=status.HTTP_201_CREATED,
)
async def create_exam_requirement(
    program_id: uuid.UUID,
    body: ExamRequirementCreate,
    service: ExamRequirementAdminService = Depends(get_exam_requirement_admin_service),
) -> ExamRequirementOut:
    try:
        requirement = await service.create(program_id, body.model_dump())
    except ProgramNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    except (InvalidScoreError, InvalidSubjectError, InvalidAltGroupError) as exc:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, str(exc))
    except ExamRequirementExistsError as exc:
        raise HTTPException(status.HTTP_409_CONFLICT, str(exc))
    return ExamRequirementOut.model_validate(requirement)


@router.patch("/exam-requirements/{requirement_id}", response_model=ExamRequirementOut)
async def update_exam_requirement(
    requirement_id: uuid.UUID,
    body: ExamRequirementUpdate,
    service: ExamRequirementAdminService = Depends(get_exam_requirement_admin_service),
) -> ExamRequirementOut:
    try:
        requirement = await service.update(
            requirement_id, body.model_dump(exclude_unset=True)
        )
    except ExamRequirementNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    except (InvalidScoreError, InvalidSubjectError, InvalidAltGroupError) as exc:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, str(exc))
    except ExamRequirementExistsError as exc:
        raise HTTPException(status.HTTP_409_CONFLICT, str(exc))
    return ExamRequirementOut.model_validate(requirement)


@router.delete(
    "/exam-requirements/{requirement_id}", status_code=status.HTTP_204_NO_CONTENT
)
async def delete_exam_requirement(
    requirement_id: uuid.UUID,
    service: ExamRequirementAdminService = Depends(get_exam_requirement_admin_service),
) -> None:
    try:
        await service.delete(requirement_id)
    except ExamRequirementNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
