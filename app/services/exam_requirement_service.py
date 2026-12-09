import uuid

from app.abstractions.errors import ProgramNotFoundError
from app.abstractions.exam_requirements import IExamRequirementRepository
from app.abstractions.programs import IPublishedProgramLookup
from app.models.exam_requirements import ExamRequirement


class ExamRequirementService:
    def __init__(
        self,
        programs: IPublishedProgramLookup,
        requirements: IExamRequirementRepository,
    ) -> None:
        self._programs = programs
        self._requirements = requirements

    async def list_published(self, program_id: uuid.UUID) -> list[ExamRequirement]:
        if await self._programs.get_published(program_id) is None:
            raise ProgramNotFoundError("Program not found")
        return await self._requirements.list_by_program(program_id)
