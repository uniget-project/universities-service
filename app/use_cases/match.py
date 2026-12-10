from fastapi import Depends

from app.db.session import SessionDep
from app.repositories.exchange_rate_repository import ExchangeRateRepository
from app.repositories.match_repository import MatchRepository
from app.services.check_service import CheckService
from app.services.match_service import MatchService
from app.use_cases.exchange_rates import get_exchange_rate_repository


def get_match_repository(session: SessionDep) -> MatchRepository:
    return MatchRepository(session)


def get_match_service(
    catalog: MatchRepository = Depends(get_match_repository),
    rates: ExchangeRateRepository = Depends(get_exchange_rate_repository),
) -> MatchService:
    return MatchService(catalog=catalog, rates=rates)


def get_check_service(
    catalog: MatchRepository = Depends(get_match_repository),
    rates: ExchangeRateRepository = Depends(get_exchange_rate_repository),
) -> CheckService:
    return CheckService(catalog=catalog, rates=rates)
