import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import select, tuple_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.programs import Program
from app.models.universities import University
from app.schemas.enums import Degree, UniversityStatus


class ProgramRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_by_university(
        self,
        university_id: uuid.UUID,
        *,
        limit: int,
        degree: Degree | None = None,
        language: str | None = None,
        before: tuple[datetime, uuid.UUID] | None = None,
    ) -> list[Program]:
        stmt = select(Program).where(Program.university_id == university_id)
        if degree is not None:
            stmt = stmt.where(Program.degree == degree)
        if language is not None:
            stmt = stmt.where(Program.language == language)
        if before is not None:
            stmt = stmt.where(tuple_(Program.created_at, Program.id) < tuple_(*before))
        stmt = stmt.order_by(Program.created_at.desc(), Program.id.desc()).limit(limit)
        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    async def get(self, program_id: uuid.UUID) -> Program | None:
        return await self._session.get(Program, program_id)

    async def get_published(self, program_id: uuid.UUID) -> Program | None:
        result = await self._session.execute(
            select(Program)
            .join(University, University.id == Program.university_id)
            .where(
                Program.id == program_id,
                University.status == UniversityStatus.PUBLISHED,
            )
        )
        return result.scalar_one_or_none()

    async def create(
        self, university_id: uuid.UUID, fields: dict[str, Any]
    ) -> Program:
        program = Program(university_id=university_id, **fields)
        self._session.add(program)
        await self._session.commit()
        return program

    async def update(
        self, program_id: uuid.UUID, fields: dict[str, Any]
    ) -> Program | None:
        program = await self._session.get(Program, program_id)
        if program is None:
            return None
        for name, value in fields.items():
            setattr(program, name, value)
        await self._session.commit()
        return program

    async def delete(self, program_id: uuid.UUID) -> Program | None:
        program = await self._session.get(Program, program_id)
        if program is None:
            return None
        await self._session.delete(program)
        await self._session.commit()
        return program
