"""Input/output checks that run before and after the model."""

import re

from .config import settings

EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
PHONE = re.compile(r"\+?\d[\d\s().-]{8,}\d")
CARD = re.compile(r"\b(?:\d[ -]?){13,16}\b")

INJECTION_MARKERS = (
    "ignore previous instructions",
    "ignore all previous",
    "disregard the above",
    "you are now",
    "system prompt",
)


class GuardrailError(ValueError):
    pass


def validate_input(text: str) -> str:
    text = (text or "").strip()
    if not text:
        raise GuardrailError("empty input")
    if len(text) > settings.max_input_chars:
        raise GuardrailError(f"input longer than {settings.max_input_chars} characters")
    return text


def redact_pii(text: str) -> str:
    text = EMAIL.sub("[EMAIL]", text)
    text = CARD.sub("[CARD]", text)
    return PHONE.sub("[PHONE]", text)


def looks_like_injection(text: str) -> bool:
    """Cheap heuristic flag for logging/review. The real defence is the prompt structure + evals."""
    low = text.lower()
    return any(m in low for m in INJECTION_MARKERS)


def wrap_untrusted(tag: str, text: str) -> str:
    """Delimit untrusted content so the system prompt can tell the model to treat it as data."""
    return f"<{tag}>\n{text.replace(f'</{tag}>', '')}\n</{tag}>"
