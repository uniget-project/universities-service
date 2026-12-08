import uuid

from fastapi import APIRouter, Depends, HTTPException, status

from app.abstractions.errors import UniversityNotFoundError
from app.core.security.deps import require_staff
from app.schemas.university import (
    UniversityAdminOut,
    UniversityCreate,
    UniversityUpdate,
)
from app.services.university_admin_service import UniversityAdminService
from app.use_cases.universities import get_university_admin_service

router = APIRouter(dependencies=[Depends(require_staff)])


@router.post("", response_model=UniversityAdminOut, status_code=status.HTTP_201_CREATED)
async def create_university(
    body: UniversityCreate,
    service: UniversityAdminService = Depends(get_university_admin_service),
) -> UniversityAdminOut:
    university = await service.create(body.model_dump())
    return UniversityAdminOut.model_validate(university)


@router.patch("/{university_id}", response_model=UniversityAdminOut)
async def update_university(
    university_id: uuid.UUID,
    body: UniversityUpdate,
    service: UniversityAdminService = Depends(get_university_admin_service),
) -> UniversityAdminOut:
    try:
        university = await service.update(
            university_id, body.model_dump(exclude_unset=True)
        )
    except UniversityNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    return UniversityAdminOut.model_validate(university)


@router.post("/{university_id}/publish", response_model=UniversityAdminOut)
async def publish_university(
    university_id: uuid.UUID,
    service: UniversityAdminService = Depends(get_university_admin_service),
) -> UniversityAdminOut:
    try:
        university = await service.publish(university_id)
    except UniversityNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    return UniversityAdminOut.model_validate(university)
