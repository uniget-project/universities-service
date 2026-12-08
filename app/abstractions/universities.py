import uuid
from datetime import datetime
from typing import Any, Protocol, runtime_checkable

from app.models.universities import University


@runtime_checkable
class IUniversityRepository(Protocol):
    async def list_published(
        self,
        *,
        limit: int,
        country: str | None = None,
        before: tuple[datetime, uuid.UUID] | None = None,
    ) -> list[University]: ...

    async def get_published(self, university_id: uuid.UUID) -> University | None: ...


@runtime_checkable
class IUniversityEditor(Protocol):
    async def create(self, fields: dict[str, Any]) -> University: ...
    async def update(
        self, university_id: uuid.UUID, fields: dict[str, Any]
    ) -> University | None: ...
