import uuid

from fastapi import APIRouter, Depends, HTTPException, status

from app.abstractions.errors import ProgramNotFoundError, ProgramsNotFoundError
from app.schemas.compare import CompareRequest, ComparisonOut
from app.schemas.match import CheckOut, CheckRequest, MatchOut, MatchRequest
from app.services.check_service import CheckService
from app.services.compare_service import CompareService
from app.services.match_service import MatchService
from app.use_cases.match import (
    get_check_service,
    get_compare_service,
    get_match_service,
)

router = APIRouter()


@router.post("/match", response_model=list[MatchOut])
async def match_universities(
    body: MatchRequest,
    service: MatchService = Depends(get_match_service),
) -> list[MatchOut]:
    return [MatchOut.model_validate(item) for item in await service.match(body)]


@router.post("/programs/compare", response_model=list[ComparisonOut])
async def compare_programs(
    body: CompareRequest,
    service: CompareService = Depends(get_compare_service),
) -> list[ComparisonOut]:
    try:
        comparisons = await service.compare(body.program_ids, body.profile)
    except ProgramsNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    return [ComparisonOut.model_validate(item) for item in comparisons]


@router.post("/programs/{program_id}/check", response_model=CheckOut)
async def check_program(
    program_id: uuid.UUID,
    body: CheckRequest,
    service: CheckService = Depends(get_check_service),
) -> CheckOut:
    try:
        check = await service.check(program_id, body)
    except ProgramNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc))
    return CheckOut.model_validate(check)
