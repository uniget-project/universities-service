from decimal import Decimal

from app.abstractions.exchange_rates import IExchangeRateEditor
from app.models.exchange_rates import ExchangeRate
from app.schemas.enums import Currency


class ExchangeRateAdminService:
    def __init__(self, rates: IExchangeRateEditor) -> None:
        self._rates = rates

    async def list_all(self) -> list[ExchangeRate]:
        return await self._rates.list_all()

    async def put(self, currency: Currency, rate_to_usd: Decimal) -> ExchangeRate:
        return await self._rates.put(currency, rate_to_usd)
