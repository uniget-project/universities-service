import uuid

from fastapi import APIRouter, Depends, HTTPException, status

from app.abstractions.errors import ProgramNotFoundError
from app.schemas.deadline import DeadlineOut
from app.services.deadline_service import DeadlineService
from app.use_cases.deadlines import get_deadline_service

router = APIRouter()


@router.get("/programs/{program_id}/deadlines", response_model=list[DeadlineOut])
async def list_deadlines(
    program_id: uuid.UUID,
    service: DeadlineService = Depends(get_deadline_service),
) -> list[DeadlineOut]:
    try:
        deadlines = await service.list_published(program_id)
    except ProgramNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    return [DeadlineOut.model_validate(item) for item in deadlines]
