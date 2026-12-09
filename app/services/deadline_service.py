import uuid

from app.abstractions.deadlines import IDeadlineRepository
from app.abstractions.errors import ProgramNotFoundError
from app.abstractions.programs import IPublishedProgramLookup
from app.models.deadlines import Deadline


class DeadlineService:
    def __init__(
        self, programs: IPublishedProgramLookup, deadlines: IDeadlineRepository
    ) -> None:
        self._programs = programs
        self._deadlines = deadlines

    async def list_published(self, program_id: uuid.UUID) -> list[Deadline]:
        if await self._programs.get_published(program_id) is None:
            raise ProgramNotFoundError("Program not found")
        return await self._deadlines.list_by_program(program_id)
