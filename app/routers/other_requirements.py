import uuid

from fastapi import APIRouter, Depends, HTTPException, status

from app.abstractions.errors import ProgramNotFoundError
from app.schemas.other_requirement import OtherRequirementOut
from app.services.other_requirement_service import OtherRequirementService
from app.use_cases.other_requirements import get_other_requirement_service

router = APIRouter()


@router.get(
    "/programs/{program_id}/other-requirements",
    response_model=list[OtherRequirementOut],
)
async def list_other_requirements(
    program_id: uuid.UUID,
    service: OtherRequirementService = Depends(get_other_requirement_service),
) -> list[OtherRequirementOut]:
    try:
        requirements = await service.list_published(program_id)
    except ProgramNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    return [OtherRequirementOut.model_validate(item) for item in requirements]
