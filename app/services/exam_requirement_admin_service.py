import uuid
from typing import Any

from app.abstractions.errors import (
    ExamRequirementExistsError,
    ExamRequirementNotFoundError,
    InvalidAltGroupError,
    InvalidScoreError,
    InvalidSubjectError,
    ProgramNotFoundError,
)
from app.abstractions.exam_requirements import IExamRequirementEditor
from app.abstractions.programs import IProgramLookup
from app.models.exam_requirements import ExamRequirement
from app.schemas.enums import Exam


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
        await self._check(program_id, None, fields)
        return await self._requirements.create(program_id, fields)

    async def update(
        self, requirement_id: uuid.UUID, fields: dict[str, Any]
    ) -> ExamRequirement:
        requirement = await self._get(requirement_id)
        await self._check(
            requirement.program_id, requirement.id, {**_values_of(requirement), **fields}
        )
        return await self._requirements.update(requirement, fields)

    async def delete(self, requirement_id: uuid.UUID) -> None:
        await self._requirements.delete(await self._get(requirement_id))

    async def _get(self, requirement_id: uuid.UUID) -> ExamRequirement:
        requirement = await self._requirements.get(requirement_id)
        if requirement is None:
            raise ExamRequirementNotFoundError("Exam requirement not found")
        return requirement

    async def _check(
        self,
        program_id: uuid.UUID,
        requirement_id: uuid.UUID | None,
        values: dict[str, Any],
    ) -> None:
        if values["min_score"] > values["max_score"]:
            raise InvalidScoreError("min_score must not exceed max_score")
        if values["exam"] == Exam.GPA and values["subject"] is not None:
            raise InvalidSubjectError("GPA requirement must not have a subject")
        others = [
            _values_of(item)
            for item in await self._requirements.list_by_program(program_id)
            if item.id != requirement_id
        ]
        if values["exam"] == Exam.GPA and any(
            item["exam"] == Exam.GPA
            and item["academic_year"] == values["academic_year"]
            and item["citizenship"] == values["citizenship"]
            and item["alt_group"] != values["alt_group"]
            for item in others
        ):
            raise InvalidAltGroupError(
                "GPA requirements of one year and citizenship must share alt_group"
            )
        if any(_slot(item) == _slot(values) for item in others):
            raise ExamRequirementExistsError(
                "Requirement already exists for this year and citizenship"
            )


_FIELDS = (
    "academic_year",
    "citizenship",
    "exam",
    "subject",
    "min_score",
    "max_score",
    "alt_group",
)


def _values_of(requirement: ExamRequirement) -> dict[str, Any]:
    return {name: getattr(requirement, name) for name in _FIELDS}


def _slot(values: dict[str, Any]) -> tuple:
    slot = (values["academic_year"], values["citizenship"], values["exam"])
    if values["exam"] == Exam.GPA:
        return slot + (values["max_score"],)
    return slot + (values["subject"],)
