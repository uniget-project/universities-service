import uuid
from dataclasses import dataclass
from datetime import datetime
from typing import Protocol, runtime_checkable

from app.models.programs import Program
from app.models.universities import University


@dataclass
class FavoriteProgram:
    id: uuid.UUID
    created_at: datetime
    program: Program
    university: University


@runtime_checkable
class IFavoriteRepository(Protocol):
    async def list_by_user(
        self,
        user_id: uuid.UUID,
        *,
        limit: int,
        before: tuple[datetime, uuid.UUID] | None = None,
    ) -> list[FavoriteProgram]: ...

    async def add(self, user_id: uuid.UUID, program_id: uuid.UUID) -> None: ...

    async def remove(self, user_id: uuid.UUID, program_id: uuid.UUID) -> None: ...
