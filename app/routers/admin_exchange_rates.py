from fastapi import APIRouter, Depends

from app.core.security.deps import require_admin
from app.schemas.enums import Currency
from app.schemas.exchange_rate import ExchangeRateIn, ExchangeRateOut
from app.services.exchange_rate_admin_service import ExchangeRateAdminService
from app.use_cases.exchange_rates import get_exchange_rate_admin_service

router = APIRouter(dependencies=[Depends(require_admin)])


@router.get("/exchange-rates", response_model=list[ExchangeRateOut])
async def list_exchange_rates(
    service: ExchangeRateAdminService = Depends(get_exchange_rate_admin_service),
) -> list[ExchangeRateOut]:
    return [ExchangeRateOut.model_validate(item) for item in await service.list_all()]


@router.put("/exchange-rates/{currency}", response_model=ExchangeRateOut)
async def put_exchange_rate(
    currency: Currency,
    body: ExchangeRateIn,
    service: ExchangeRateAdminService = Depends(get_exchange_rate_admin_service),
) -> ExchangeRateOut:
    return ExchangeRateOut.model_validate(await service.put(currency, body.rate_to_usd))
