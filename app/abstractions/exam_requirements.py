import uuid
from typing import Any, Protocol, runtime_checkable

from app.models.exam_requirements import ExamRequirement


@runtime_checkable
class IExamRequirementRepository(Protocol):
    async def list_by_program(self, program_id: uuid.UUID) -> list[ExamRequirement]: ...


@runtime_checkable
class IExamRequirementEditor(IExamRequirementRepository, Protocol):
    async def get(self, requirement_id: uuid.UUID) -> ExamRequirement | None: ...

    async def create(
        self, program_id: uuid.UUID, fields: dict[str, Any]
    ) -> ExamRequirement: ...

    async def update(
        self, requirement: ExamRequirement, fields: dict[str, Any]
    ) -> ExamRequirement: ...

    async def delete(self, requirement: ExamRequirement) -> None: ...
