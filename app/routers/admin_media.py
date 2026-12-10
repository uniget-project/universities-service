import uuid

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status

from app.abstractions.errors import (
    GalleryOrderError,
    MediaNotFoundError,
    MediaTooLargeError,
    UniversityNotFoundError,
    UnsupportedMediaTypeError,
)
from app.core.security.deps import require_admin
from app.schemas.enums import MediaKind
from app.schemas.media import GalleryOrder, MediaOut, MediaSetOut
from app.services.media_admin_service import MAX_MEDIA_SIZE, MediaAdminService
from app.use_cases.media import get_media_admin_service

router = APIRouter(dependencies=[Depends(require_admin)])


@router.get("/universities/{university_id}/media", response_model=MediaSetOut)
async def list_media(
    university_id: uuid.UUID,
    service: MediaAdminService = Depends(get_media_admin_service),
) -> MediaSetOut:
    try:
        media = await service.list_all(university_id)
    except UniversityNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    return MediaSetOut.model_validate(media)


@router.post(
    "/universities/{university_id}/media",
    response_model=MediaOut,
    status_code=status.HTTP_201_CREATED,
)
async def upload_media(
    university_id: uuid.UUID,
    kind: MediaKind = Form(),
    file: UploadFile = File(),
    service: MediaAdminService = Depends(get_media_admin_service),
) -> MediaOut:
    try:
        media = await service.upload(
            university_id, kind, file.content_type, await file.read(MAX_MEDIA_SIZE + 1)
        )
    except UniversityNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    except UnsupportedMediaTypeError as exc:
        raise HTTPException(status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, str(exc))
    except MediaTooLargeError as exc:
        raise HTTPException(status.HTTP_413_CONTENT_TOO_LARGE, str(exc))
    return MediaOut.model_validate(media)


@router.put("/universities/{university_id}/media/gallery", response_model=list[MediaOut])
async def reorder_gallery(
    university_id: uuid.UUID,
    body: GalleryOrder,
    service: MediaAdminService = Depends(get_media_admin_service),
) -> list[MediaOut]:
    try:
        gallery = await service.reorder(university_id, body.ids)
    except UniversityNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    except GalleryOrderError as exc:
        raise HTTPException(status.HTTP_409_CONFLICT, str(exc))
    return [MediaOut.model_validate(item) for item in gallery]


@router.delete("/media/{media_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_media(
    media_id: uuid.UUID,
    service: MediaAdminService = Depends(get_media_admin_service),
) -> None:
    try:
        await service.delete(media_id)
    except MediaNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
