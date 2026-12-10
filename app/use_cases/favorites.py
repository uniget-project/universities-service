from fastapi import Depends

from app.db.session import SessionDep
from app.repositories.favorite_repository import FavoriteRepository
from app.repositories.program_repository import ProgramRepository
from app.services.favorite_service import FavoriteService
from app.use_cases.programs import get_program_repository


def get_favorite_repository(session: SessionDep) -> FavoriteRepository:
    return FavoriteRepository(session)


def get_favorite_service(
    programs: ProgramRepository = Depends(get_program_repository),
    favorites: FavoriteRepository = Depends(get_favorite_repository),
) -> FavoriteService:
    return FavoriteService(programs=programs, favorites=favorites)
