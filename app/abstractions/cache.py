import uuid
from typing import Protocol, runtime_checkable


@runtime_checkable
class IUniversityPageCache(Protocol):
    async def get(self, university_id: uuid.UUID, view: str) -> str | None: ...

    async def put(self, university_id: uuid.UUID, view: str, value: str) -> None: ...


@runtime_checkable
class IUniversityCacheInvalidator(Protocol):
    async def drop(self, university_id: uuid.UUID) -> None: ...
