import uuid
from datetime import datetime
from typing import Any, Protocol, runtime_checkable

from app.models.universities import University
from app.schemas.enums import UniversityStatus


@runtime_checkable
class IPublishedUniversityLookup(Protocol):
    async def get_published(self, university_id: uuid.UUID) -> University | None: ...


@runtime_checkable
class IUniversityRepository(IPublishedUniversityLookup, Protocol):
    async def list_published(
        self,
        *,
        limit: int,
        country: str | None = None,
        before: tuple[datetime, uuid.UUID] | None = None,
    ) -> list[University]: ...

    async def search_published(self, query: str, *, limit: int) -> list[University]: ...


@runtime_checkable
class IUniversityLookup(Protocol):
    async def get(self, university_id: uuid.UUID) -> University | None: ...


@runtime_checkable
class IUniversityEditor(IUniversityLookup, Protocol):
    async def list_all(
        self,
        *,
        limit: int,
        status: UniversityStatus | None = None,
        before: tuple[datetime, uuid.UUID] | None = None,
    ) -> list[University]: ...

    async def create(self, fields: dict[str, Any]) -> University: ...
    async def update(
        self, university_id: uuid.UUID, fields: dict[str, Any]
    ) -> University | None: ...
