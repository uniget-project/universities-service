from fastapi import APIRouter, Depends

from app.schemas.match import MatchOut, MatchRequest
from app.services.match_service import MatchService
from app.use_cases.match import get_match_service

router = APIRouter()


@router.post("/match", response_model=list[MatchOut])
async def match_universities(
    body: MatchRequest,
    service: MatchService = Depends(get_match_service),
) -> list[MatchOut]:
    return [MatchOut.model_validate(item) for item in await service.match(body)]
