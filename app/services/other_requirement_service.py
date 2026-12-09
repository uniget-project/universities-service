import uuid

from app.abstractions.errors import ProgramNotFoundError
from app.abstractions.other_requirements import IOtherRequirementRepository
from app.abstractions.programs import IPublishedProgramLookup
from app.models.other_requirements import OtherRequirement


class OtherRequirementService:
    def __init__(
        self,
        programs: IPublishedProgramLookup,
        requirements: IOtherRequirementRepository,
    ) -> None:
        self._programs = programs
        self._requirements = requirements

    async def list_published(self, program_id: uuid.UUID) -> list[OtherRequirement]:
        if await self._programs.get_published(program_id) is None:
            raise ProgramNotFoundError("Program not found")
        return await self._requirements.list_by_program(program_id)
