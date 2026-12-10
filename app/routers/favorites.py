import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.abstractions.errors import InvalidCursorError, ProgramNotFoundError
from app.core.security.deps import get_current_user
from app.schemas.favorite import FavoriteOut, FavoritePageSchema
from app.services.favorite_service import FavoriteService
from app.use_cases.favorites import get_favorite_service

router = APIRouter()


@router.get("/favorites", response_model=FavoritePageSchema)
async def list_favorites(
    limit: int = Query(20, ge=1, le=100),
    cursor: str | None = Query(None, max_length=256),
    user_id: uuid.UUID = Depends(get_current_user),
    service: FavoriteService = Depends(get_favorite_service),
) -> FavoritePageSchema:
    try:
        page = await service.list_by_user(user_id, limit=limit, cursor=cursor)
    except InvalidCursorError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc))
    return FavoritePageSchema(
        items=[FavoriteOut.model_validate(item) for item in page.items],
        next_cursor=page.next_cursor,
    )


@router.put("/favorites/{program_id}", status_code=status.HTTP_204_NO_CONTENT)
async def add_favorite(
    program_id: uuid.UUID,
    user_id: uuid.UUID = Depends(get_current_user),
    service: FavoriteService = Depends(get_favorite_service),
) -> None:
    try:
        await service.add(user_id, program_id)
    except ProgramNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))


@router.delete("/favorites/{program_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_favorite(
    program_id: uuid.UUID,
    user_id: uuid.UUID = Depends(get_current_user),
    service: FavoriteService = Depends(get_favorite_service),
) -> None:
    await service.remove(user_id, program_id)
