"""Run the logic on a saved event: python scripts/invoke_local.py tests/events/pubsub.json"""

import json
import logging
import sys
from pathlib import Path

from {{project_slug}} import events
from {{project_slug}}.config import load_settings
from {{project_slug}}.core import MemoryStore, process


def parse(raw: dict) -> list[events.Event]:
    if "message" in raw:
        return [events.from_pubsub(raw)]
    if "Records" in raw:
        return events.from_s3(raw)
    if "detail-type" in raw:
        return [events.from_eventbridge(raw)]
    if "bucket" in raw and "name" in raw:
        return [events.from_gcs(raw, event_id="local")]
    raise SystemExit("unrecognised event shape")


def main(path: str) -> None:
    logging.basicConfig(level="INFO")
    raw = json.loads(Path(path).read_text())
    store = MemoryStore()
    for ev in parse(raw):
        print(json.dumps(process(ev, load_settings(), store), indent=2))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "tests/events/pubsub.json")
