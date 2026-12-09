import uuid
from typing import Any

from app.abstractions.errors import ProgramNotFoundError, ScholarshipNotFoundError
from app.abstractions.programs import IProgramLookup
from app.abstractions.scholarships import IScholarshipEditor
from app.models.scholarships import Scholarship


class ScholarshipAdminService:
    def __init__(
        self, programs: IProgramLookup, scholarships: IScholarshipEditor
    ) -> None:
        self._programs = programs
        self._scholarships = scholarships

    async def list_all(self, program_id: uuid.UUID) -> list[Scholarship]:
        if await self._programs.get(program_id) is None:
            raise ProgramNotFoundError("Program not found")
        return await self._scholarships.list_by_program(program_id)

    async def create(
        self, program_id: uuid.UUID, fields: dict[str, Any]
    ) -> Scholarship:
        if await self._programs.get(program_id) is None:
            raise ProgramNotFoundError("Program not found")
        return await self._scholarships.create(program_id, fields)

    async def update(
        self, scholarship_id: uuid.UUID, fields: dict[str, Any]
    ) -> Scholarship:
        return await self._scholarships.update(await self._get(scholarship_id), fields)

    async def delete(self, scholarship_id: uuid.UUID) -> None:
        await self._scholarships.delete(await self._get(scholarship_id))

    async def _get(self, scholarship_id: uuid.UUID) -> Scholarship:
        scholarship = await self._scholarships.get(scholarship_id)
        if scholarship is None:
            raise ScholarshipNotFoundError("Scholarship not found")
        return scholarship
