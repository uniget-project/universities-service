import uuid

from fastapi import APIRouter, Depends, HTTPException, status

from app.abstractions.errors import (
    InvalidAmountError,
    OtherRequirementExistsError,
    OtherRequirementNotFoundError,
    ProgramNotFoundError,
)
from app.core.security.deps import require_admin
from app.schemas.other_requirement import (
    OtherRequirementCreate,
    OtherRequirementOut,
    OtherRequirementUpdate,
)
from app.services.other_requirement_admin_service import OtherRequirementAdminService
from app.use_cases.other_requirements import get_other_requirement_admin_service

router = APIRouter(dependencies=[Depends(require_admin)])


@router.get(
    "/programs/{program_id}/other-requirements",
    response_model=list[OtherRequirementOut],
)
async def list_other_requirements(
    program_id: uuid.UUID,
    service: OtherRequirementAdminService = Depends(get_other_requirement_admin_service),
) -> list[OtherRequirementOut]:
    try:
        requirements = await service.list_all(program_id)
    except ProgramNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    return [OtherRequirementOut.model_validate(item) for item in requirements]


@router.post(
    "/programs/{program_id}/other-requirements",
    response_model=OtherRequirementOut,
    status_code=status.HTTP_201_CREATED,
)
async def create_other_requirement(
    program_id: uuid.UUID,
    body: OtherRequirementCreate,
    service: OtherRequirementAdminService = Depends(get_other_requirement_admin_service),
) -> OtherRequirementOut:
    try:
        requirement = await service.create(program_id, body.model_dump())
    except ProgramNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    except InvalidAmountError as exc:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, str(exc))
    except OtherRequirementExistsError as exc:
        raise HTTPException(status.HTTP_409_CONFLICT, str(exc))
    return OtherRequirementOut.model_validate(requirement)


@router.patch(
    "/other-requirements/{requirement_id}", response_model=OtherRequirementOut
)
async def update_other_requirement(
    requirement_id: uuid.UUID,
    body: OtherRequirementUpdate,
    service: OtherRequirementAdminService = Depends(get_other_requirement_admin_service),
) -> OtherRequirementOut:
    try:
        requirement = await service.update(
            requirement_id, body.model_dump(exclude_unset=True)
        )
    except OtherRequirementNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    except InvalidAmountError as exc:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, str(exc))
    except OtherRequirementExistsError as exc:
        raise HTTPException(status.HTTP_409_CONFLICT, str(exc))
    return OtherRequirementOut.model_validate(requirement)


@router.delete(
    "/other-requirements/{requirement_id}", status_code=status.HTTP_204_NO_CONTENT
)
async def delete_other_requirement(
    requirement_id: uuid.UUID,
    service: OtherRequirementAdminService = Depends(get_other_requirement_admin_service),
) -> None:
    try:
        await service.delete(requirement_id)
    except OtherRequirementNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
