import uuid

from fastapi import APIRouter, Depends, HTTPException, status

from app.abstractions.errors import (
    DeadlineExistsError,
    DeadlineNotFoundError,
    ProgramNotFoundError,
)
from app.core.security.deps import require_admin
from app.schemas.deadline import DeadlineCreate, DeadlineOut, DeadlineUpdate
from app.services.deadline_admin_service import DeadlineAdminService
from app.use_cases.deadlines import get_deadline_admin_service

router = APIRouter(dependencies=[Depends(require_admin)])


@router.get("/programs/{program_id}/deadlines", response_model=list[DeadlineOut])
async def list_deadlines(
    program_id: uuid.UUID,
    service: DeadlineAdminService = Depends(get_deadline_admin_service),
) -> list[DeadlineOut]:
    try:
        deadlines = await service.list_all(program_id)
    except ProgramNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    return [DeadlineOut.model_validate(item) for item in deadlines]


@router.post(
    "/programs/{program_id}/deadlines",
    response_model=DeadlineOut,
    status_code=status.HTTP_201_CREATED,
)
async def create_deadline(
    program_id: uuid.UUID,
    body: DeadlineCreate,
    service: DeadlineAdminService = Depends(get_deadline_admin_service),
) -> DeadlineOut:
    try:
        deadline = await service.create(program_id, body.model_dump())
    except ProgramNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    except DeadlineExistsError as exc:
        raise HTTPException(status.HTTP_409_CONFLICT, str(exc))
    return DeadlineOut.model_validate(deadline)


@router.patch("/deadlines/{deadline_id}", response_model=DeadlineOut)
async def update_deadline(
    deadline_id: uuid.UUID,
    body: DeadlineUpdate,
    service: DeadlineAdminService = Depends(get_deadline_admin_service),
) -> DeadlineOut:
    try:
        deadline = await service.update(deadline_id, body.model_dump(exclude_unset=True))
    except DeadlineNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    except DeadlineExistsError as exc:
        raise HTTPException(status.HTTP_409_CONFLICT, str(exc))
    return DeadlineOut.model_validate(deadline)


@router.delete("/deadlines/{deadline_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_deadline(
    deadline_id: uuid.UUID,
    service: DeadlineAdminService = Depends(get_deadline_admin_service),
) -> None:
    try:
        await service.delete(deadline_id)
    except DeadlineNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
