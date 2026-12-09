import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.deadlines import Deadline


class DeadlineRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_by_program(self, program_id: uuid.UUID) -> list[Deadline]:
        result = await self._session.execute(
            select(Deadline)
            .where(Deadline.program_id == program_id)
            .order_by(Deadline.academic_year.desc(), Deadline.due_on)
        )
        return list(result.scalars().all())

    async def get(self, deadline_id: uuid.UUID) -> Deadline | None:
        return await self._session.get(Deadline, deadline_id)

    async def create(
        self, program_id: uuid.UUID, fields: dict[str, Any]
    ) -> Deadline:
        deadline = Deadline(program_id=program_id, **fields)
        self._session.add(deadline)
        await self._session.commit()
        return deadline

    async def update(self, deadline: Deadline, fields: dict[str, Any]) -> Deadline:
        for name, value in fields.items():
            setattr(deadline, name, value)
        await self._session.commit()
        return deadline

    async def delete(self, deadline: Deadline) -> None:
        await self._session.delete(deadline)
        await self._session.commit()
