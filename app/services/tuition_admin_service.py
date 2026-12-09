import uuid
from typing import Any

from app.abstractions.errors import (
    ProgramNotFoundError,
    TuitionExistsError,
    TuitionNotFoundError,
)
from app.abstractions.programs import IProgramLookup
from app.abstractions.tuition import ITuitionEditor
from app.models.tuition import Tuition


class TuitionAdminService:
    def __init__(self, programs: IProgramLookup, tuition: ITuitionEditor) -> None:
        self._programs = programs
        self._tuition = tuition

    async def list_all(self, program_id: uuid.UUID) -> list[Tuition]:
        if await self._programs.get(program_id) is None:
            raise ProgramNotFoundError("Program not found")
        return await self._tuition.list_by_program(program_id)

    async def create(self, program_id: uuid.UUID, fields: dict[str, Any]) -> Tuition:
        if await self._programs.get(program_id) is None:
            raise ProgramNotFoundError("Program not found")
        await self._require_free_slot(
            program_id, fields["academic_year"], fields["citizenship"]
        )
        return await self._tuition.create(program_id, fields)

    async def update(self, tuition_id: uuid.UUID, fields: dict[str, Any]) -> Tuition:
        tuition = await self._get(tuition_id)
        year = fields.get("academic_year", tuition.academic_year)
        citizenship = fields.get("citizenship", tuition.citizenship)
        if (year, citizenship) != (tuition.academic_year, tuition.citizenship):
            await self._require_free_slot(tuition.program_id, year, citizenship)
        return await self._tuition.update(tuition, fields)

    async def delete(self, tuition_id: uuid.UUID) -> None:
        await self._tuition.delete(await self._get(tuition_id))

    async def _get(self, tuition_id: uuid.UUID) -> Tuition:
        tuition = await self._tuition.get(tuition_id)
        if tuition is None:
            raise TuitionNotFoundError("Tuition not found")
        return tuition

    async def _require_free_slot(
        self, program_id: uuid.UUID, year: int, citizenship: str
    ) -> None:
        prices = await self._tuition.list_by_program(program_id)
        if any(
            price.academic_year == year and price.citizenship == citizenship
            for price in prices
        ):
            raise TuitionExistsError("Price for this year and citizenship already exists")
