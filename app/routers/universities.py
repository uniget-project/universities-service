import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.abstractions.errors import InvalidCursorError, UniversityNotFoundError
from app.schemas.university import UniversityCard, UniversityOut, UniversityPageSchema
from app.services.university_service import UniversityService
from app.use_cases.universities import get_university_service

router = APIRouter()


@router.get("", response_model=UniversityPageSchema)
async def list_universities(
    limit: int = Query(20, ge=1, le=100),
    country: str | None = Query(None, pattern="^[A-Z]{2}$"),
    cursor: str | None = Query(None, max_length=256),
    service: UniversityService = Depends(get_university_service),
) -> UniversityPageSchema:
    try:
        page = await service.list_published(
            limit=limit, country=country, cursor=cursor
        )
    except InvalidCursorError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc))
    return UniversityPageSchema(
        items=[UniversityCard.model_validate(item) for item in page.items],
        next_cursor=page.next_cursor,
    )


@router.get("/search", response_model=list[UniversityCard])
async def search_universities(
    q: str = Query(..., min_length=1, max_length=200),
    limit: int = Query(20, ge=1, le=50),
    service: UniversityService = Depends(get_university_service),
) -> list[UniversityCard]:
    universities = await service.search(q, limit=limit)
    return [UniversityCard.model_validate(item) for item in universities]


@router.get("/{university_id}", response_model=UniversityOut)
async def get_university(
    university_id: uuid.UUID,
    service: UniversityService = Depends(get_university_service),
) -> UniversityOut:
    try:
        university = await service.get_published(university_id)
    except UniversityNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    return UniversityOut.model_validate(university)
