import uuid
from typing import Any, Protocol, runtime_checkable

from app.models.university_media import UniversityMedia


@runtime_checkable
class IMediaRepository(Protocol):
    async def list_by_university(
        self, university_id: uuid.UUID
    ) -> list[UniversityMedia]: ...


@runtime_checkable
class IMediaEditor(IMediaRepository, Protocol):
    async def get(self, media_id: uuid.UUID) -> UniversityMedia | None: ...

    async def create(
        self, university_id: uuid.UUID, fields: dict[str, Any]
    ) -> UniversityMedia: ...

    async def update(
        self, media: UniversityMedia, fields: dict[str, Any]
    ) -> UniversityMedia: ...

    async def reorder(self, gallery: list[UniversityMedia]) -> None: ...

    async def delete(self, media: UniversityMedia) -> None: ...


@runtime_checkable
class IMediaStorage(Protocol):
    async def put(self, key: str, data: bytes, content_type: str) -> None: ...

    async def delete(self, key: str) -> None: ...
