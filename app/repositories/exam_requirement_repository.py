import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.exam_requirements import ExamRequirement


class ExamRequirementRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_by_program(self, program_id: uuid.UUID) -> list[ExamRequirement]:
        result = await self._session.execute(
            select(ExamRequirement)
            .where(ExamRequirement.program_id == program_id)
            .order_by(
                ExamRequirement.academic_year.desc(),
                ExamRequirement.alt_group,
                ExamRequirement.exam,
            )
        )
        return list(result.scalars().all())

    async def get(self, requirement_id: uuid.UUID) -> ExamRequirement | None:
        return await self._session.get(ExamRequirement, requirement_id)

    async def create(
        self, program_id: uuid.UUID, fields: dict[str, Any]
    ) -> ExamRequirement:
        requirement = ExamRequirement(program_id=program_id, **fields)
        self._session.add(requirement)
        await self._session.commit()
        return requirement

    async def update(
        self, requirement: ExamRequirement, fields: dict[str, Any]
    ) -> ExamRequirement:
        for name, value in fields.items():
            setattr(requirement, name, value)
        await self._session.commit()
        return requirement

    async def delete(self, requirement: ExamRequirement) -> None:
        await self._session.delete(requirement)
        await self._session.commit()
