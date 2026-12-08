import uuid
from typing import Any, Protocol, runtime_checkable

from app.models.tuition import Tuition


@runtime_checkable
class ITuitionRepository(Protocol):
    async def list_by_program(self, program_id: uuid.UUID) -> list[Tuition]: ...


@runtime_checkable
class ITuitionEditor(ITuitionRepository, Protocol):
    async def get(self, tuition_id: uuid.UUID) -> Tuition | None: ...

    async def create(
        self, program_id: uuid.UUID, fields: dict[str, Any]
    ) -> Tuition: ...

    async def update(self, tuition: Tuition, fields: dict[str, Any]) -> Tuition: ...

    async def delete(self, tuition: Tuition) -> None: ...
