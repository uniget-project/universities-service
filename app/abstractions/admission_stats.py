import uuid
from typing import Any, Protocol, runtime_checkable

from app.models.admission_stats import AdmissionStat


@runtime_checkable
class IAdmissionStatRepository(Protocol):
    async def list_by_program(self, program_id: uuid.UUID) -> list[AdmissionStat]: ...


@runtime_checkable
class IAdmissionStatEditor(IAdmissionStatRepository, Protocol):
    async def get(self, stat_id: uuid.UUID) -> AdmissionStat | None: ...

    async def create(
        self, program_id: uuid.UUID, fields: dict[str, Any]
    ) -> AdmissionStat: ...

    async def update(
        self, stat: AdmissionStat, fields: dict[str, Any]
    ) -> AdmissionStat: ...

    async def delete(self, stat: AdmissionStat) -> None: ...
