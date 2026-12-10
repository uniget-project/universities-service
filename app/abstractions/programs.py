import uuid
from datetime import datetime
from typing import Any, Protocol, runtime_checkable

from app.models.programs import Program
from app.schemas.enums import Degree


@runtime_checkable
class IProgramRepository(Protocol):
    async def list_by_university(
        self,
        university_id: uuid.UUID,
        *,
        limit: int,
        degree: Degree | None = None,
        language: str | None = None,
        before: tuple[datetime, uuid.UUID] | None = None,
    ) -> list[Program]: ...


@runtime_checkable
class IProgramEditor(IProgramRepository, Protocol):
    async def create(
        self, university_id: uuid.UUID, fields: dict[str, Any]
    ) -> Program: ...

    async def update(
        self, program_id: uuid.UUID, fields: dict[str, Any]
    ) -> Program | None: ...

    async def delete(self, program_id: uuid.UUID) -> Program | None: ...


@runtime_checkable
class IProgramLookup(Protocol):
    async def get(self, program_id: uuid.UUID) -> Program | None: ...


@runtime_checkable
class IPublishedProgramLookup(Protocol):
    async def get_published(self, program_id: uuid.UUID) -> Program | None: ...
