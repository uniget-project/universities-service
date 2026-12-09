import uuid
from typing import Any, Protocol, runtime_checkable

from app.models.deadlines import Deadline


@runtime_checkable
class IDeadlineRepository(Protocol):
    async def list_by_program(self, program_id: uuid.UUID) -> list[Deadline]: ...


@runtime_checkable
class IDeadlineEditor(IDeadlineRepository, Protocol):
    async def get(self, deadline_id: uuid.UUID) -> Deadline | None: ...

    async def create(
        self, program_id: uuid.UUID, fields: dict[str, Any]
    ) -> Deadline: ...

    async def update(self, deadline: Deadline, fields: dict[str, Any]) -> Deadline: ...

    async def delete(self, deadline: Deadline) -> None: ...
