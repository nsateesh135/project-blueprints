"""Structured JSON logs for every LLM call.

Ship them to Cloud Logging / CloudWatch, or swap for OpenTelemetry."""

import json
import logging

log = logging.getLogger("llm")


def log_llm_call(**fields) -> None:
    fields.pop("text", None)  # never log full responses by default (PII); log ids + numbers
    log.info(json.dumps({"event": "llm_call", **fields}))
