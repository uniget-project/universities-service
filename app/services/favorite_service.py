import uuid

from app.abstractions.errors import ProgramNotFoundError
from app.abstractions.favorites import FavoriteProgram, IFavoriteRepository
from app.abstractions.programs import IPublishedProgramLookup
from app.services._cursor import decode_cursor
from app.services._page import Page, cut_page


class FavoriteService:
    def __init__(
        self, programs: IPublishedProgramLookup, favorites: IFavoriteRepository
    ) -> None:
        self._programs = programs
        self._favorites = favorites

    async def list_by_user(
        self, user_id: uuid.UUID, *, limit: int, cursor: str | None = None
    ) -> Page[FavoriteProgram]:
        before = decode_cursor(cursor) if cursor else None
        items = await self._favorites.list_by_user(
            user_id, limit=limit + 1, before=before
        )
        return cut_page(items, limit)

    async def add(self, user_id: uuid.UUID, program_id: uuid.UUID) -> None:
        if await self._programs.get_published(program_id) is None:
            raise ProgramNotFoundError("Program not found")
        await self._favorites.add(user_id, program_id)

    async def remove(self, user_id: uuid.UUID, program_id: uuid.UUID) -> None:
        await self._favorites.remove(user_id, program_id)
