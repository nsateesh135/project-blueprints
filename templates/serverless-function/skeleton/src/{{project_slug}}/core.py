"""Business logic. No cloud SDK types in signatures, so it is unit-testable."""

import logging
from typing import Protocol

from .config import Settings
from .events import Event

log = logging.getLogger(__name__)


class ProcessedStore(Protocol):
    """Remembers which event ids are done.

    Prod: Firestore / DynamoDB conditional write, or MERGE on event_id.
    """

    def seen(self, event_id: str) -> bool: ...
    def mark(self, event_id: str) -> None: ...


class MemoryStore:
    def __init__(self) -> None:
        self._ids: set[str] = set()

    def seen(self, event_id: str) -> bool:
        return event_id in self._ids

    def mark(self, event_id: str) -> None:
        self._ids.add(event_id)


def process(event: Event, settings: Settings, store: ProcessedStore) -> dict:
    """Idempotent: a redelivered event is acknowledged without doing the work twice.
    Raise on failure so the platform retries and, eventually, dead-letters the event."""
    if store.seen(event.id):
        log.info("skipping duplicate event %s", event.id)
        return {"status": "duplicate", "event_id": event.id}
    log.info("processing %s event %s", event.source, event.id)
    result = {"status": "ok", "event_id": event.id, "target": settings.target, "input": event.payload}
    # TODO: the actual work (download file, call API, write to BigQuery/S3)
    store.mark(event.id)
    return result
