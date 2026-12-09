import uuid
from decimal import Decimal
from typing import Any

from app.abstractions.errors import (
    ExamRequirementExistsError,
    ExamRequirementNotFoundError,
    InvalidScoreError,
    ProgramNotFoundError,
)
from app.abstractions.exam_requirements import IExamRequirementEditor
from app.abstractions.programs import IProgramLookup
from app.models.exam_requirements import ExamRequirement


class ExamRequirementAdminService:
    def __init__(
        self, programs: IProgramLookup, requirements: IExamRequirementEditor
    ) -> None:
        self._programs = programs
        self._requirements = requirements

    async def list_all(self, program_id: uuid.UUID) -> list[ExamRequirement]:
        if await self._programs.get(program_id) is None:
            raise ProgramNotFoundError("Program not found")
        return await self._requirements.list_by_program(program_id)

    async def create(
        self, program_id: uuid.UUID, fields: dict[str, Any]
    ) -> ExamRequirement:
        if await self._programs.get(program_id) is None:
            raise ProgramNotFoundError("Program not found")
        _check_scores(fields["min_score"], fields["max_score"])
        await self._require_free_slot(
            program_id, tuple(fields[name] for name in _SLOT)
        )
        return await self._requirements.create(program_id, fields)

    async def update(
        self, requirement_id: uuid.UUID, fields: dict[str, Any]
    ) -> ExamRequirement:
        requirement = await self._get(requirement_id)
        _check_scores(
            fields.get("min_score", requirement.min_score),
            fields.get("max_score", requirement.max_score),
        )
        slot = tuple(fields.get(name, getattr(requirement, name)) for name in _SLOT)
        if slot != _slot_of(requirement):
            await self._require_free_slot(requirement.program_id, slot)
        return await self._requirements.update(requirement, fields)

    async def delete(self, requirement_id: uuid.UUID) -> None:
        await self._requirements.delete(await self._get(requirement_id))

    async def _get(self, requirement_id: uuid.UUID) -> ExamRequirement:
        requirement = await self._requirements.get(requirement_id)
        if requirement is None:
            raise ExamRequirementNotFoundError("Exam requirement not found")
        return requirement

    async def _require_free_slot(self, program_id: uuid.UUID, slot: tuple) -> None:
        requirements = await self._requirements.list_by_program(program_id)
        if any(_slot_of(item) == slot for item in requirements):
            raise ExamRequirementExistsError(
                "Requirement for this year, citizenship, exam and subject already exists"
            )


_SLOT = ("academic_year", "citizenship", "exam", "subject")


def _slot_of(requirement: ExamRequirement) -> tuple:
    return tuple(getattr(requirement, name) for name in _SLOT)


def _check_scores(min_score: Decimal, max_score: Decimal) -> None:
    if min_score > max_score:
        raise InvalidScoreError("min_score must not exceed max_score")
