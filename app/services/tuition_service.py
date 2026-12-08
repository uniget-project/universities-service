import uuid

from app.abstractions.errors import ProgramNotFoundError
from app.abstractions.programs import IPublishedProgramLookup
from app.abstractions.tuition import ITuitionRepository
from app.models.tuition import Tuition


class TuitionService:
    def __init__(
        self, programs: IPublishedProgramLookup, tuition: ITuitionRepository
    ) -> None:
        self._programs = programs
        self._tuition = tuition

    async def list_published(self, program_id: uuid.UUID) -> list[Tuition]:
        if await self._programs.get_published(program_id) is None:
            raise ProgramNotFoundError("Program not found")
        return await self._tuition.list_by_program(program_id)
