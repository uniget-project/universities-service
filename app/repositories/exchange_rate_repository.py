from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.exchange_rates import ExchangeRate


class ExchangeRateRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_all(self) -> list[ExchangeRate]:
        result = await self._session.execute(
            select(ExchangeRate).order_by(ExchangeRate.currency)
        )
        return list(result.scalars().all())

    async def get(self, currency: str) -> ExchangeRate | None:
        return await self._session.get(ExchangeRate, currency)

    async def put(self, currency: str, rate_to_usd: Decimal) -> ExchangeRate:
        stmt = insert(ExchangeRate).values(currency=currency, rate_to_usd=rate_to_usd)
        result = await self._session.execute(
            stmt.on_conflict_do_update(
                index_elements=[ExchangeRate.currency],
                set_={"rate_to_usd": stmt.excluded.rate_to_usd, "updated_at": func.now()},
            ).returning(ExchangeRate)
        )
        rate = result.scalar_one()
        await self._session.commit()
        return rate
