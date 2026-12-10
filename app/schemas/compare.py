import uuid
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, Field

from app.schemas.admission_stat import AdmissionStatOut
from app.schemas.deadline import DeadlineOut
from app.schemas.exam_requirement import ExamRequirementOut
from app.schemas.match import CheckOut, CheckRequest
from app.schemas.other_requirement import OtherRequirementOut
from app.schemas.program import ProgramOut
from app.schemas.scholarship import ScholarshipOut
from app.schemas.tuition import TuitionOut
from app.schemas.university import UniversityOut


def _unique(ids: list[uuid.UUID]) -> list[uuid.UUID]:
    if len(set(ids)) != len(ids):
        raise ValueError("program_ids must be unique")
    return ids


class CompareRequest(BaseModel):
    program_ids: Annotated[
        list[uuid.UUID], Field(min_length=2, max_length=5), AfterValidator(_unique)
    ]
    profile: CheckRequest | None = None


class ComparisonOut(BaseModel):
    university: UniversityOut
    program: ProgramOut
    tuition: list[TuitionOut]
    exam_requirements: list[ExamRequirementOut]
    other_requirements: list[OtherRequirementOut]
    deadlines: list[DeadlineOut]
    scholarships: list[ScholarshipOut]
    admission_stats: list[AdmissionStatOut]
    check: CheckOut | None

    model_config = ConfigDict(from_attributes=True)
