import uuid
from datetime import date

from pydantic import BaseModel, ConfigDict

from app.schemas.enums import Citizenship, DeadlineKind
from app.schemas.tuition import AcademicYear


class DeadlineOut(BaseModel):
    id: uuid.UUID
    program_id: uuid.UUID
    academic_year: int
    kind: str
    citizenship: str | None
    due_on: date

    model_config = ConfigDict(from_attributes=True)


class DeadlineCreate(BaseModel):
    academic_year: AcademicYear
    kind: DeadlineKind
    citizenship: Citizenship | None = None
    due_on: date


class DeadlineUpdate(BaseModel):
    academic_year: AcademicYear = None
    kind: DeadlineKind = None
    citizenship: Citizenship | None = None
    due_on: date = None
