import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.other_requirements import OtherRequirement


class OtherRequirementRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_by_program(self, program_id: uuid.UUID) -> list[OtherRequirement]:
        result = await self._session.execute(
            select(OtherRequirement)
            .where(OtherRequirement.program_id == program_id)
            .order_by(
                OtherRequirement.academic_year.desc(),
                OtherRequirement.kind,
                OtherRequirement.citizenship,
            )
        )
        return list(result.scalars().all())

    async def get(self, requirement_id: uuid.UUID) -> OtherRequirement | None:
        return await self._session.get(OtherRequirement, requirement_id)

    async def create(
        self, program_id: uuid.UUID, fields: dict[str, Any]
    ) -> OtherRequirement:
        requirement = OtherRequirement(program_id=program_id, **fields)
        self._session.add(requirement)
        await self._session.commit()
        return requirement

    async def update(
        self, requirement: OtherRequirement, fields: dict[str, Any]
    ) -> OtherRequirement:
        for name, value in fields.items():
            setattr(requirement, name, value)
        await self._session.commit()
        return requirement

    async def delete(self, requirement: OtherRequirement) -> None:
        await self._session.delete(requirement)
        await self._session.commit()
