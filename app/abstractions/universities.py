import uuid
from datetime import datetime
from typing import Protocol, runtime_checkable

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
