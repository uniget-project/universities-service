import uuid

from fastapi import APIRouter, Depends, HTTPException, status

from app.abstractions.errors import (
    ProgramNotFoundError,
    TuitionExistsError,
    TuitionNotFoundError,
)
from app.core.security.deps import require_staff
from app.schemas.tuition import TuitionCreate, TuitionOut, TuitionUpdate
from app.services.tuition_admin_service import TuitionAdminService
from app.use_cases.tuition import get_tuition_admin_service

router = APIRouter(dependencies=[Depends(require_staff)])


@router.get("/programs/{program_id}/tuition", response_model=list[TuitionOut])
async def list_tuition(
    program_id: uuid.UUID,
    service: TuitionAdminService = Depends(get_tuition_admin_service),
) -> list[TuitionOut]:
    try:
        prices = await service.list_all(program_id)
    except ProgramNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    return [TuitionOut.model_validate(price) for price in prices]


@router.post(
    "/programs/{program_id}/tuition",
    response_model=TuitionOut,
    status_code=status.HTTP_201_CREATED,
)
async def create_tuition(
    program_id: uuid.UUID,
    body: TuitionCreate,
    service: TuitionAdminService = Depends(get_tuition_admin_service),
) -> TuitionOut:
    try:
        tuition = await service.create(program_id, body.model_dump())
    except ProgramNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    except TuitionExistsError as exc:
        raise HTTPException(status.HTTP_409_CONFLICT, str(exc))
    return TuitionOut.model_validate(tuition)


@router.patch("/tuition/{tuition_id}", response_model=TuitionOut)
async def update_tuition(
    tuition_id: uuid.UUID,
    body: TuitionUpdate,
    service: TuitionAdminService = Depends(get_tuition_admin_service),
) -> TuitionOut:
    try:
        tuition = await service.update(tuition_id, body.model_dump(exclude_unset=True))
    except TuitionNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    except TuitionExistsError as exc:
        raise HTTPException(status.HTTP_409_CONFLICT, str(exc))
    return TuitionOut.model_validate(tuition)


@router.delete("/tuition/{tuition_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_tuition(
    tuition_id: uuid.UUID,
    service: TuitionAdminService = Depends(get_tuition_admin_service),
) -> None:
    try:
        await service.delete(tuition_id)
    except TuitionNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
