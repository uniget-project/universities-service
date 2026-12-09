import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.tuition import Tuition


class TuitionRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_by_program(self, program_id: uuid.UUID) -> list[Tuition]:
        result = await self._session.execute(
            select(Tuition)
            .where(Tuition.program_id == program_id)
            .order_by(Tuition.academic_year.desc(), Tuition.citizenship)
        )
        return list(result.scalars().all())

    async def get(self, tuition_id: uuid.UUID) -> Tuition | None:
        return await self._session.get(Tuition, tuition_id)

    async def create(
        self, program_id: uuid.UUID, fields: dict[str, Any]
    ) -> Tuition:
        tuition = Tuition(program_id=program_id, **fields)
        self._session.add(tuition)
        await self._session.commit()
        return tuition

    async def update(self, tuition: Tuition, fields: dict[str, Any]) -> Tuition:
        for name, value in fields.items():
            setattr(tuition, name, value)
        await self._session.commit()
        return tuition

    async def delete(self, tuition: Tuition) -> None:
        await self._session.delete(tuition)
        await self._session.commit()
