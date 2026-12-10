from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.schemas.program import ProgramOut
from app.schemas.university import UniversityCard


class FavoriteOut(BaseModel):
    program: ProgramOut
    university: UniversityCard
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class FavoritePageSchema(BaseModel):
    items: list[FavoriteOut]
    next_cursor: str | None
