import uuid
from typing import Any

from app.abstractions.cache import IUniversityCacheInvalidator
from app.abstractions.errors import ProgramNotFoundError, UniversityNotFoundError
from app.abstractions.programs import IProgramEditor
from app.abstractions.universities import IUniversityLookup
from app.models.programs import Program
from app.services._cursor import decode_cursor
from app.services._page import Page, cut_page


class ProgramAdminService:
    def __init__(
        self,
        universities: IUniversityLookup,
        programs: IProgramEditor,
        cache: IUniversityCacheInvalidator,
    ) -> None:
        self._universities = universities
        self._programs = programs
        self._cache = cache

    async def list_all(
        self,
        university_id: uuid.UUID,
        *,
        limit: int,
        cursor: str | None = None,
    ) -> Page[Program]:
        before = decode_cursor(cursor) if cursor else None
        await self._require_university(university_id)
        items = await self._programs.list_by_university(
            university_id, limit=limit + 1, before=before
        )
        return cut_page(items, limit)

    async def create(
        self, university_id: uuid.UUID, fields: dict[str, Any]
    ) -> Program:
        await self._require_university(university_id)
        program = await self._programs.create(university_id, fields)
        await self._cache.drop(university_id)
        return program

    async def update(self, program_id: uuid.UUID, fields: dict[str, Any]) -> Program:
        program = await self._programs.update(program_id, fields)
        if program is None:
            raise ProgramNotFoundError("Program not found")
        await self._cache.drop(program.university_id)
        return program

    async def delete(self, program_id: uuid.UUID) -> None:
        program = await self._programs.delete(program_id)
        if program is None:
            raise ProgramNotFoundError("Program not found")
        await self._cache.drop(program.university_id)

    async def _require_university(self, university_id: uuid.UUID) -> None:
        if await self._universities.get(university_id) is None:
            raise UniversityNotFoundError("University not found")
