import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.abstractions.errors import (
    InvalidCursorError,
    ProgramNotFoundError,
    UniversityNotFoundError,
)
from app.core.security.deps import require_admin
from app.schemas.program import (
    ProgramCreate,
    ProgramOut,
    ProgramPageSchema,
    ProgramUpdate,
)
from app.services.program_admin_service import ProgramAdminService
from app.use_cases.programs import get_program_admin_service

router = APIRouter(dependencies=[Depends(require_admin)])


@router.get("/universities/{university_id}/programs", response_model=ProgramPageSchema)
async def list_programs(
    university_id: uuid.UUID,
    limit: int = Query(20, ge=1, le=100),
    cursor: str | None = Query(None, max_length=256),
    service: ProgramAdminService = Depends(get_program_admin_service),
) -> ProgramPageSchema:
    try:
        page = await service.list_all(university_id, limit=limit, cursor=cursor)
    except InvalidCursorError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc))
    except UniversityNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    return ProgramPageSchema(
        items=[ProgramOut.model_validate(item) for item in page.items],
        next_cursor=page.next_cursor,
    )


@router.post(
    "/universities/{university_id}/programs",
    response_model=ProgramOut,
    status_code=status.HTTP_201_CREATED,
)
async def create_program(
    university_id: uuid.UUID,
    body: ProgramCreate,
    service: ProgramAdminService = Depends(get_program_admin_service),
) -> ProgramOut:
    try:
        program = await service.create(university_id, body.model_dump())
    except UniversityNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    return ProgramOut.model_validate(program)


@router.patch("/programs/{program_id}", response_model=ProgramOut)
async def update_program(
    program_id: uuid.UUID,
    body: ProgramUpdate,
    service: ProgramAdminService = Depends(get_program_admin_service),
) -> ProgramOut:
    try:
        program = await service.update(program_id, body.model_dump(exclude_unset=True))
    except ProgramNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    return ProgramOut.model_validate(program)


@router.delete("/programs/{program_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_program(
    program_id: uuid.UUID,
    service: ProgramAdminService = Depends(get_program_admin_service),
) -> None:
    try:
        await service.delete(program_id)
    except ProgramNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
