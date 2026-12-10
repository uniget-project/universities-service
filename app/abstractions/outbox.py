from datetime import datetime
from typing import Protocol, runtime_checkable

from app.models.outbox import OutboxEvent


@runtime_checkable
class IOutboxRepository(Protocol):
    async def take_pending(self, limit: int) -> list[OutboxEvent]: ...

    async def mark_published(self, events: list[OutboxEvent]) -> None: ...


@runtime_checkable
class IOutboxCleaner(Protocol):
    async def delete_published_before(self, cutoff: datetime) -> int: ...


@runtime_checkable
class IEventPublisher(Protocol):
    async def publish(self, stream: str, fields: dict[str, str]) -> None: ...
