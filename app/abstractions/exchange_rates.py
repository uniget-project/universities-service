from decimal import Decimal
from typing import Protocol, runtime_checkable

from app.models.exchange_rates import ExchangeRate


@runtime_checkable
class IExchangeRateLookup(Protocol):
    async def get(self, currency: str) -> ExchangeRate | None: ...


@runtime_checkable
class IExchangeRateEditor(Protocol):
    async def list_all(self) -> list[ExchangeRate]: ...

    async def put(self, currency: str, rate_to_usd: Decimal) -> ExchangeRate: ...
