import uuid

from fastapi import APIRouter, Depends, HTTPException, status

from app.abstractions.errors import ProgramNotFoundError
from app.schemas.scholarship import ScholarshipOut
from app.services.scholarship_service import ScholarshipService
from app.use_cases.scholarships import get_scholarship_service

router = APIRouter()


@router.get("/programs/{program_id}/scholarships", response_model=list[ScholarshipOut])
async def list_scholarships(
    program_id: uuid.UUID,
    service: ScholarshipService = Depends(get_scholarship_service),
) -> list[ScholarshipOut]:
    try:
        scholarships = await service.list_published(program_id)
    except ProgramNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    return [ScholarshipOut.model_validate(item) for item in scholarships]
