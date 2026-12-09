import uuid

from app.abstractions.errors import (
    GalleryOrderError,
    MediaNotFoundError,
    MediaTooLargeError,
    UniversityNotFoundError,
    UnsupportedMediaTypeError,
)
from app.abstractions.media import IMediaEditor, IMediaStorage
from app.abstractions.universities import IUniversityLookup
from app.models.university_media import UniversityMedia
from app.schemas.enums import MediaKind
from app.services._media import MediaSet, group_media

MAX_MEDIA_SIZE = 5 * 1024 * 1024

EXTENSIONS = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp"}


class MediaAdminService:
    def __init__(
        self,
        universities: IUniversityLookup,
        media: IMediaEditor,
        storage: IMediaStorage,
    ) -> None:
        self._universities = universities
        self._media = media
        self._storage = storage

    async def list_all(self, university_id: uuid.UUID) -> MediaSet:
        return group_media(await self._list(university_id))

    async def upload(
        self,
        university_id: uuid.UUID,
        kind: MediaKind,
        content_type: str | None,
        data: bytes,
    ) -> UniversityMedia:
        extension = EXTENSIONS.get(content_type)
        if extension is None:
            raise UnsupportedMediaTypeError("Only JPEG, PNG and WebP images are allowed")
        if len(data) > MAX_MEDIA_SIZE:
            raise MediaTooLargeError("Image is larger than 5 MB")
        media = group_media(await self._list(university_id))
        key = f"{university_id}/{uuid.uuid4()}.{extension}"
        await self._storage.put(key, data, content_type)
        if kind == MediaKind.GALLERY:
            position = max((item.position for item in media.gallery), default=-1) + 1
            return await self._media.create(
                university_id, {"kind": kind, "key": key, "position": position}
            )
        if media.logo is None:
            return await self._media.create(university_id, {"kind": kind, "key": key})
        old_key = media.logo.key
        logo = await self._media.update(media.logo, {"key": key})
        await self._storage.delete(old_key)
        return logo

    async def reorder(
        self, university_id: uuid.UUID, ids: list[uuid.UUID]
    ) -> list[UniversityMedia]:
        gallery = {
            item.id: item for item in group_media(await self._list(university_id)).gallery
        }
        if len(ids) != len(gallery) or set(ids) != gallery.keys():
            raise GalleryOrderError("Ids must match the current gallery")
        ordered = [gallery[media_id] for media_id in ids]
        await self._media.reorder(ordered)
        return ordered

    async def delete(self, media_id: uuid.UUID) -> None:
        media = await self._media.get(media_id)
        if media is None:
            raise MediaNotFoundError("Media not found")
        await self._media.delete(media)
        await self._storage.delete(media.key)

    async def _list(self, university_id: uuid.UUID) -> list[UniversityMedia]:
        if await self._universities.get(university_id) is None:
            raise UniversityNotFoundError("University not found")
        return await self._media.list_by_university(university_id)
