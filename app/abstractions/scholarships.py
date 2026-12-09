import uuid
from typing import Any, Protocol, runtime_checkable

from app.models.scholarships import Scholarship


@runtime_checkable
class IScholarshipRepository(Protocol):
    async def list_by_program(self, program_id: uuid.UUID) -> list[Scholarship]: ...


@runtime_checkable
class IScholarshipEditor(IScholarshipRepository, Protocol):
    async def get(self, scholarship_id: uuid.UUID) -> Scholarship | None: ...

    async def create(
        self, program_id: uuid.UUID, fields: dict[str, Any]
    ) -> Scholarship: ...

    async def update(
        self, scholarship: Scholarship, fields: dict[str, Any]
    ) -> Scholarship: ...

    async def delete(self, scholarship: Scholarship) -> None: ...
