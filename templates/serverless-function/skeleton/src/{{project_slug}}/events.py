"""Turn each trigger's payload into one Event shape, so core.py never sees cloud-specific JSON."""

import base64
import json
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Event:
    id: str  # idempotency key
    source: str  # pubsub | gcs | eventbridge | s3
    payload: dict = field(default_factory=dict)


def from_pubsub(envelope: dict) -> Event:
    """Pub/Sub push body or CloudEvent data: {"message": {"data": base64, "messageId": ...}}."""
    msg = envelope["message"]
    raw = base64.b64decode(msg.get("data", "")).decode() if msg.get("data") else "{}"
    return Event(id=msg.get("messageId") or msg["message_id"], source="pubsub", payload=json.loads(raw))


def from_gcs(data: dict, event_id: str) -> Event:
    return Event(id=event_id, source="gcs", payload={"bucket": data["bucket"], "name": data["name"]})


def from_eventbridge(event: dict) -> Event:
    return Event(id=event["id"], source="eventbridge", payload=event.get("detail") or {})


def from_s3(event: dict) -> list[Event]:
    out = []
    for r in event.get("Records", []):
        key = r["s3"]["object"]["key"]
        bucket = r["s3"]["bucket"]["name"]
        etag = r["s3"]["object"].get("eTag", "")
        out.append(Event(id=f"{bucket}/{key}/{etag}", source="s3", payload={"bucket": bucket, "name": key}))
    return out
