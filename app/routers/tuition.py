import uuid

from fastapi import APIRouter, Depends, HTTPException, status

from app.abstractions.errors import ProgramNotFoundError
from app.schemas.tuition import TuitionOut
from app.services.tuition_service import TuitionService
from app.use_cases.tuition import get_tuition_service

router = APIRouter()


@router.get("/programs/{program_id}/tuition", response_model=list[TuitionOut])
async def list_tuition(
    program_id: uuid.UUID,
    service: TuitionService = Depends(get_tuition_service),
) -> list[TuitionOut]:
    try:
        prices = await service.list_published(program_id)
    except ProgramNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    return [TuitionOut.model_validate(price) for price in prices]
