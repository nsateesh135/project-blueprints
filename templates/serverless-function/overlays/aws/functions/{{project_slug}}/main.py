"""Lambda entry point (async invocations: EventBridge schedule, S3 notifications).
Raise = Lambda retries (maximum_retry_attempts), then sends the event to the on-failure SQS DLQ."""

import logging

from {{project_slug}}.config import load_settings
from {{project_slug}}.core import MemoryStore, process
from {{project_slug}}.events import from_eventbridge, from_s3

settings = load_settings()
logging.getLogger().setLevel(settings.log_level)
store = MemoryStore()  # replace with DynamoDB conditional writes for cross-invocation idempotency


def handler(event, context):
    events = from_s3(event) if "Records" in event else [from_eventbridge(event)]
    return [process(ev, settings, store) for ev in events]
