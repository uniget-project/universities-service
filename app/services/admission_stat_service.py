import uuid

from app.abstractions.admission_stats import IAdmissionStatRepository
from app.abstractions.errors import ProgramNotFoundError
from app.abstractions.programs import IPublishedProgramLookup
from app.models.admission_stats import AdmissionStat


class AdmissionStatService:
    def __init__(
        self, programs: IPublishedProgramLookup, stats: IAdmissionStatRepository
    ) -> None:
        self._programs = programs
        self._stats = stats

    async def list_published(self, program_id: uuid.UUID) -> list[AdmissionStat]:
        if await self._programs.get_published(program_id) is None:
            raise ProgramNotFoundError("Program not found")
        return await self._stats.list_by_program(program_id)
