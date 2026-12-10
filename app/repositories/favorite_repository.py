import uuid
from datetime import datetime

from sqlalchemy import delete, select, tuple_
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.abstractions.favorites import FavoriteProgram
from app.models.favorites import Favorite
from app.models.programs import Program
from app.models.universities import University
from app.schemas.enums import UniversityStatus


class FavoriteRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_by_user(
        self,
        user_id: uuid.UUID,
        *,
        limit: int,
        before: tuple[datetime, uuid.UUID] | None = None,
    ) -> list[FavoriteProgram]:
        stmt = (
            select(Favorite.id, Favorite.created_at, Program, University)
            .join(Program, Program.id == Favorite.program_id)
            .join(University, University.id == Program.university_id)
            .where(
                Favorite.user_id == user_id,
                University.status == UniversityStatus.PUBLISHED,
            )
        )
        if before is not None:
            stmt = stmt.where(tuple_(Favorite.created_at, Favorite.id) < tuple_(*before))
        stmt = stmt.order_by(Favorite.created_at.desc(), Favorite.id.desc()).limit(limit)
        result = await self._session.execute(stmt)
        return [
            FavoriteProgram(
                id=row.id,
                created_at=row.created_at,
                program=row.Program,
                university=row.University,
            )
            for row in result
        ]

    async def add(self, user_id: uuid.UUID, program_id: uuid.UUID) -> None:
        await self._session.execute(
            insert(Favorite)
            .values(user_id=user_id, program_id=program_id)
            .on_conflict_do_nothing(index_elements=["user_id", "program_id"])
        )
        await self._session.commit()

    async def remove(self, user_id: uuid.UUID, program_id: uuid.UUID) -> None:
        await self._session.execute(
            delete(Favorite).where(
                Favorite.user_id == user_id, Favorite.program_id == program_id
            )
        )
        await self._session.commit()
