from datetime import datetime, timedelta, timezone

from app.abstractions.outbox import IOutboxCleaner


class OutboxCleanupService:
    def __init__(self, outbox: IOutboxCleaner) -> None:
        self._outbox = outbox

    async def cleanup(self, retention: timedelta) -> int:
        return await self._outbox.delete_published_before(
            datetime.now(timezone.utc) - retention
        )
