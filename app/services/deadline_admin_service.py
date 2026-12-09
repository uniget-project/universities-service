import uuid
from typing import Any

from app.abstractions.deadlines import IDeadlineEditor
from app.abstractions.errors import (
    DeadlineExistsError,
    DeadlineNotFoundError,
    ProgramNotFoundError,
)
from app.abstractions.programs import IProgramLookup
from app.models.deadlines import Deadline


class DeadlineAdminService:
    def __init__(self, programs: IProgramLookup, deadlines: IDeadlineEditor) -> None:
        self._programs = programs
        self._deadlines = deadlines

    async def list_all(self, program_id: uuid.UUID) -> list[Deadline]:
        if await self._programs.get(program_id) is None:
            raise ProgramNotFoundError("Program not found")
        return await self._deadlines.list_by_program(program_id)

    async def create(self, program_id: uuid.UUID, fields: dict[str, Any]) -> Deadline:
        if await self._programs.get(program_id) is None:
            raise ProgramNotFoundError("Program not found")
        await self._require_free_slot(
            program_id, fields["academic_year"], fields["kind"], fields["citizenship"]
        )
        return await self._deadlines.create(program_id, fields)

    async def update(self, deadline_id: uuid.UUID, fields: dict[str, Any]) -> Deadline:
        deadline = await self._get(deadline_id)
        slot = (
            fields.get("academic_year", deadline.academic_year),
            fields.get("kind", deadline.kind),
            fields.get("citizenship", deadline.citizenship),
        )
        if slot != (deadline.academic_year, deadline.kind, deadline.citizenship):
            await self._require_free_slot(deadline.program_id, *slot)
        return await self._deadlines.update(deadline, fields)

    async def delete(self, deadline_id: uuid.UUID) -> None:
        await self._deadlines.delete(await self._get(deadline_id))

    async def _get(self, deadline_id: uuid.UUID) -> Deadline:
        deadline = await self._deadlines.get(deadline_id)
        if deadline is None:
            raise DeadlineNotFoundError("Deadline not found")
        return deadline

    async def _require_free_slot(
        self, program_id: uuid.UUID, year: int, kind: str, citizenship: str | None
    ) -> None:
        deadlines = await self._deadlines.list_by_program(program_id)
        if any(
            (item.academic_year, item.kind, item.citizenship) == (year, kind, citizenship)
            for item in deadlines
        ):
            raise DeadlineExistsError("Deadline for this year, kind and citizenship already exists")
