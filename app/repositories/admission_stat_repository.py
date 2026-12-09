import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.admission_stats import AdmissionStat


class AdmissionStatRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_by_program(self, program_id: uuid.UUID) -> list[AdmissionStat]:
        result = await self._session.execute(
            select(AdmissionStat)
            .where(AdmissionStat.program_id == program_id)
            .order_by(
                AdmissionStat.academic_year.desc(),
                AdmissionStat.exam,
                AdmissionStat.citizenship,
            )
        )
        return list(result.scalars().all())

    async def get(self, stat_id: uuid.UUID) -> AdmissionStat | None:
        return await self._session.get(AdmissionStat, stat_id)

    async def create(
        self, program_id: uuid.UUID, fields: dict[str, Any]
    ) -> AdmissionStat:
        stat = AdmissionStat(program_id=program_id, **fields)
        self._session.add(stat)
        await self._session.commit()
        return stat

    async def update(
        self, stat: AdmissionStat, fields: dict[str, Any]
    ) -> AdmissionStat:
        for name, value in fields.items():
            setattr(stat, name, value)
        await self._session.commit()
        return stat

    async def delete(self, stat: AdmissionStat) -> None:
        await self._session.delete(stat)
        await self._session.commit()
