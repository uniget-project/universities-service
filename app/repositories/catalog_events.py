import uuid
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.outbox import OutboxEvent
from app.models.programs import Program
from app.models.universities import University

UNIVERSITY_CREATED = "university.created"
UNIVERSITY_UPDATED = "university.updated"


def record_catalog_events(session: Session, *_) -> None:
    for item in session.new:
        if isinstance(item, University):
            item.id = item.id or uuid.uuid4()
    created = {item.id for item in session.new if isinstance(item, University)}
    touched = [item for item in session.dirty if session.is_modified(item)]
    touched += [*session.new, *session.deleted]
    updated = {_university_id(item) for item in touched} - created - {None}
    session.add_all(
        [_event(UNIVERSITY_CREATED, university_id) for university_id in created]
        + [_event(UNIVERSITY_UPDATED, university_id) for university_id in updated]
    )


def _university_id(item: object) -> uuid.UUID | None:
    if isinstance(item, University):
        return item.id
    if isinstance(item, Program):
        return item.university_id
    return None


def _event(event_type: str, university_id: uuid.UUID) -> OutboxEvent:
    event_id = uuid.uuid4()
    return OutboxEvent(
        id=event_id,
        event_type=event_type,
        payload={
            "event_id": str(event_id),
            "university_id": str(university_id),
            "occurred_at": datetime.now(timezone.utc).isoformat(),
        },
    )
