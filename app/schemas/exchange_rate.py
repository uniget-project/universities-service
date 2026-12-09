from datetime import datetime
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

Rate = Annotated[Decimal, Field(gt=0, max_digits=18, decimal_places=10)]


class ExchangeRateOut(BaseModel):
    currency: str
    rate_to_usd: Decimal
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ExchangeRateIn(BaseModel):
    rate_to_usd: Rate
