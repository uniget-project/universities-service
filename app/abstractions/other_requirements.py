import uuid
from typing import Any, Protocol, runtime_checkable

from app.models.other_requirements import OtherRequirement


@runtime_checkable
class IOtherRequirementRepository(Protocol):
    async def list_by_program(self, program_id: uuid.UUID) -> list[OtherRequirement]: ...


@runtime_checkable
class IOtherRequirementEditor(IOtherRequirementRepository, Protocol):
    async def get(self, requirement_id: uuid.UUID) -> OtherRequirement | None: ...

    async def create(
        self, program_id: uuid.UUID, fields: dict[str, Any]
    ) -> OtherRequirement: ...

    async def update(
        self, requirement: OtherRequirement, fields: dict[str, Any]
    ) -> OtherRequirement: ...

    async def delete(self, requirement: OtherRequirement) -> None: ...
