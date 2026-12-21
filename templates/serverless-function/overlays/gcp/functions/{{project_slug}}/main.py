"""Cloud Run function (HTTP) receiving Pub/Sub push messages.
Return 2xx = ack. Raise / non-2xx = Pub/Sub retries with backoff, then dead-letters."""

import logging

import functions_framework

from {{project_slug}}.config import load_settings
from {{project_slug}}.core import MemoryStore, process
from {{project_slug}}.events import from_pubsub

settings = load_settings()
logging.basicConfig(level=settings.log_level)
store = MemoryStore()  # replace with a durable store (Firestore) for cross-instance idempotency


@functions_framework.http
def handler(request):
    envelope = request.get_json(silent=True)
    if not envelope or "message" not in envelope:
        return ("bad request: not a Pub/Sub push", 400)  # permanent error → don't retry forever
    result = process(from_pubsub(envelope), settings, store)
    return (result, 200)
