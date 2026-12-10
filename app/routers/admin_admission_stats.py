import uuid

from fastapi import APIRouter, Depends, HTTPException, status

from app.abstractions.errors import (
    AdmissionStatExistsError,
    AdmissionStatNotFoundError,
    InvalidCountError,
    InvalidScoreError,
    ProgramNotFoundError,
)
from app.core.security.deps import require_admin
from app.schemas.admission_stat import (
    AdmissionStatCreate,
    AdmissionStatOut,
    AdmissionStatUpdate,
)
from app.services.admission_stat_admin_service import AdmissionStatAdminService
from app.use_cases.admission_stats import get_admission_stat_admin_service

router = APIRouter(dependencies=[Depends(require_admin)])


@router.get("/programs/{program_id}/admission-stats", response_model=list[AdmissionStatOut])
async def list_admission_stats(
    program_id: uuid.UUID,
    service: AdmissionStatAdminService = Depends(get_admission_stat_admin_service),
) -> list[AdmissionStatOut]:
    try:
        stats = await service.list_all(program_id)
    except ProgramNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    return [AdmissionStatOut.model_validate(item) for item in stats]


@router.post(
    "/programs/{program_id}/admission-stats",
    response_model=AdmissionStatOut,
    status_code=status.HTTP_201_CREATED,
)
async def create_admission_stat(
    program_id: uuid.UUID,
    body: AdmissionStatCreate,
    service: AdmissionStatAdminService = Depends(get_admission_stat_admin_service),
) -> AdmissionStatOut:
    try:
        stat = await service.create(program_id, body.model_dump())
    except ProgramNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    except (InvalidScoreError, InvalidCountError) as exc:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, str(exc))
    except AdmissionStatExistsError as exc:
        raise HTTPException(status.HTTP_409_CONFLICT, str(exc))
    return AdmissionStatOut.model_validate(stat)


@router.patch("/admission-stats/{stat_id}", response_model=AdmissionStatOut)
async def update_admission_stat(
    stat_id: uuid.UUID,
    body: AdmissionStatUpdate,
    service: AdmissionStatAdminService = Depends(get_admission_stat_admin_service),
) -> AdmissionStatOut:
    try:
        stat = await service.update(stat_id, body.model_dump(exclude_unset=True))
    except AdmissionStatNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    except (InvalidScoreError, InvalidCountError) as exc:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, str(exc))
    except AdmissionStatExistsError as exc:
        raise HTTPException(status.HTTP_409_CONFLICT, str(exc))
    return AdmissionStatOut.model_validate(stat)


@router.delete("/admission-stats/{stat_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_admission_stat(
    stat_id: uuid.UUID,
    service: AdmissionStatAdminService = Depends(get_admission_stat_admin_service),
) -> None:
    try:
        await service.delete(stat_id)
    except AdmissionStatNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
