import uuid

from fastapi import APIRouter, Depends, HTTPException, status

from app.abstractions.errors import ProgramNotFoundError
from app.schemas.admission_stat import AdmissionStatOut
from app.services.admission_stat_service import AdmissionStatService
from app.use_cases.admission_stats import get_admission_stat_service

router = APIRouter()


@router.get("/programs/{program_id}/admission-stats", response_model=list[AdmissionStatOut])
async def list_admission_stats(
    program_id: uuid.UUID,
    service: AdmissionStatService = Depends(get_admission_stat_service),
) -> list[AdmissionStatOut]:
    try:
        stats = await service.list_published(program_id)
    except ProgramNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    return [AdmissionStatOut.model_validate(item) for item in stats]
