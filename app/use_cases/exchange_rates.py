from fastapi import Depends

from app.db.session import SessionDep
from app.repositories.exchange_rate_repository import ExchangeRateRepository
from app.services.exchange_rate_admin_service import ExchangeRateAdminService


def get_exchange_rate_repository(session: SessionDep) -> ExchangeRateRepository:
    return ExchangeRateRepository(session)


def get_exchange_rate_admin_service(
    rates: ExchangeRateRepository = Depends(get_exchange_rate_repository),
) -> ExchangeRateAdminService:
    return ExchangeRateAdminService(rates=rates)
