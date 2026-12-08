import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.abstractions.errors import InvalidCursorError, UniversityNotFoundError
from app.core.security.deps import require_staff
from app.schemas.enums import UniversityStatus
from app.schemas.university import (
    UniversityAdminOut,
    UniversityAdminPageSchema,
    UniversityCreate,
    UniversityUpdate,
)
from app.services.university_admin_service import UniversityAdminService
from app.use_cases.universities import get_university_admin_service

router = APIRouter(dependencies=[Depends(require_staff)])


@router.get("", response_model=UniversityAdminPageSchema)
async def list_universities(
    limit: int = Query(20, ge=1, le=100),
    university_status: UniversityStatus | None = Query(None, alias="status"),
    cursor: str | None = Query(None, max_length=256),
    service: UniversityAdminService = Depends(get_university_admin_service),
) -> UniversityAdminPageSchema:
    try:
        page = await service.list_all(
            limit=limit, status=university_status, cursor=cursor
        )
    except InvalidCursorError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc))
    return UniversityAdminPageSchema(
        items=[UniversityAdminOut.model_validate(item) for item in page.items],
        next_cursor=page.next_cursor,
    )


@router.get("/{university_id}", response_model=UniversityAdminOut)
async def get_university(
    university_id: uuid.UUID,
    service: UniversityAdminService = Depends(get_university_admin_service),
) -> UniversityAdminOut:
    try:
        university = await service.get(university_id)
    except UniversityNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    return UniversityAdminOut.model_validate(university)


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
