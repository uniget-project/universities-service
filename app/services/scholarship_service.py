import uuid

from app.abstractions.errors import ProgramNotFoundError
from app.abstractions.programs import IPublishedProgramLookup
from app.abstractions.scholarships import IScholarshipRepository
from app.models.scholarships import Scholarship


class ScholarshipService:
    def __init__(
        self, programs: IPublishedProgramLookup, scholarships: IScholarshipRepository
    ) -> None:
        self._programs = programs
        self._scholarships = scholarships

    async def list_published(self, program_id: uuid.UUID) -> list[Scholarship]:
        if await self._programs.get_published(program_id) is None:
            raise ProgramNotFoundError("Program not found")
        return await self._scholarships.list_by_program(program_id)
