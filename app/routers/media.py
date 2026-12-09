import uuid

from fastapi import APIRouter, Depends, HTTPException, status

from app.abstractions.errors import UniversityNotFoundError
from app.schemas.media import MediaSetOut
from app.services.media_service import MediaService
from app.use_cases.media import get_media_service

router = APIRouter()


@router.get("/universities/{university_id}/media", response_model=MediaSetOut)
async def list_media(
    university_id: uuid.UUID,
    service: MediaService = Depends(get_media_service),
) -> MediaSetOut:
    try:
        media = await service.list_published(university_id)
    except UniversityNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    return MediaSetOut.model_validate(media)
