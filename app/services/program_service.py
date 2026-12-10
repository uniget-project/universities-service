import uuid

from app.abstractions.errors import ProgramNotFoundError, UniversityNotFoundError
from app.abstractions.programs import IProgramRepository, IPublishedProgramLookup
from app.abstractions.universities import IPublishedUniversityLookup
from app.models.programs import Program
from app.schemas.enums import Degree
from app.services._cursor import decode_cursor
from app.services._page import Page, cut_page


class ProgramService:
    def __init__(
        self,
        universities: IPublishedUniversityLookup,
        programs: IProgramRepository,
        lookup: IPublishedProgramLookup,
    ) -> None:
        self._universities = universities
        self._programs = programs
        self._lookup = lookup

    async def get_published(self, program_id: uuid.UUID) -> Program:
        program = await self._lookup.get_published(program_id)
        if program is None:
            raise ProgramNotFoundError("Program not found")
        return program

    async def list_published(
        self,
        university_id: uuid.UUID,
        *,
        limit: int,
        degree: Degree | None = None,
        language: str | None = None,
        cursor: str | None = None,
    ) -> Page[Program]:
        before = decode_cursor(cursor) if cursor else None
        if await self._universities.get_published(university_id) is None:
            raise UniversityNotFoundError("University not found")
        items = await self._programs.list_by_university(
            university_id,
            limit=limit + 1,
            degree=degree,
            language=language,
            before=before,
        )
        return cut_page(items, limit)
