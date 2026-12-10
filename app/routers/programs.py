import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.abstractions.errors import (
    InvalidCursorError,
    ProgramNotFoundError,
    UniversityNotFoundError,
)
from app.schemas.enums import Degree
from app.schemas.program import ProgramOut, ProgramPageSchema
from app.services.program_service import ProgramService
from app.use_cases.programs import get_program_service

router = APIRouter()


@router.get("/universities/{university_id}/programs", response_model=ProgramPageSchema)
async def list_programs(
    university_id: uuid.UUID,
    limit: int = Query(20, ge=1, le=100),
    degree: Degree | None = None,
    language: str | None = Query(None, pattern="^[a-z]{2}$"),
    cursor: str | None = Query(None, max_length=256),
    service: ProgramService = Depends(get_program_service),
) -> ProgramPageSchema:
    try:
        page = await service.list_published(
            university_id,
            limit=limit,
            degree=degree,
            language=language,
            cursor=cursor,
        )
    except InvalidCursorError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc))
    except UniversityNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    return ProgramPageSchema(
        items=[ProgramOut.model_validate(item) for item in page.items],
        next_cursor=page.next_cursor,
    )


@router.get("/programs/{program_id}", response_model=ProgramOut)
async def get_program(
    program_id: uuid.UUID,
    service: ProgramService = Depends(get_program_service),
) -> ProgramOut:
    try:
        program = await service.get_published(program_id)
    except ProgramNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    return ProgramOut.model_validate(program)
