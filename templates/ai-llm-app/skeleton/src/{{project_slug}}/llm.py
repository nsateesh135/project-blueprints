"""The only module that talks to the LLM provider.

Retries: the SDK retries rate limits / 5xx itself (max_retries). Refusals: server-side fallbacks re-run the
request on a fallback model. Every call is logged with model, latency, tokens and cost, and a daily budget
is enforced. Swap providers by changing this file only.
"""

from __future__ import annotations

import time
from dataclasses import dataclass

from .config import settings
from .observability import log_llm_call

# USD per 1M tokens (input, output). Keep in sync with the provider's price list.
PRICES = {
    "claude-opus-5-5": (4.00, 20.00),
    "claude-sonnet-5-5": (2.00, 10.00),
    "claude-haiku-5-5": (0.10, 0.50),
}

FALLBACK_BETA = "server-side-fallback-2026-07-01"


class BudgetExceeded(RuntimeError):
    pass


class RefusedError(RuntimeError):
    pass


@dataclass
class LLMResult:
    text: str
    model: str
    input_tokens: int
    output_tokens: int
    cost_usd: float
    latency_ms: int


class Budget:
    """In-process daily spend counter. Use Redis/Firestore for multi-instance deployments."""

    def __init__(self, limit_usd: float):
        self.limit_usd = limit_usd
        self.day = time.strftime("%Y-%m-%d")
        self.spent_usd = 0.0

    def check(self) -> None:
        today = time.strftime("%Y-%m-%d")
        if today != self.day:
            self.day, self.spent_usd = today, 0.0
        if self.spent_usd >= self.limit_usd:
            raise BudgetExceeded(f"daily LLM budget of ${self.limit_usd} reached")

    def add(self, usd: float) -> None:
        self.spent_usd += usd


def cost_usd(model: str, input_tokens: int, output_tokens: int) -> float:
    pin, pout = PRICES.get(model, (0.0, 0.0))
    return (input_tokens * pin + output_tokens * pout) / 1_000_000


def default_client():
    import anthropic  # imported lazily so tests can inject a fake client

    return anthropic.Anthropic(max_retries=3)


class LLM:
    def __init__(self, client=None, model: str | None = None, budget: Budget | None = None):
        self.client = client or default_client()
        self.model = model or settings.model
        self.budget = budget or Budget(settings.max_cost_usd_per_day)

    def complete(
        self, system: str, user: str, *, prompt_version: str = "", max_tokens: int | None = None
    ) -> LLMResult:
        self.budget.check()
        start = time.perf_counter()
        response = self.client.beta.messages.create(
            model=self.model,
            max_tokens=max_tokens or settings.max_tokens,
            system=system,
            messages=[{"role": "user", "content": user}],
            output_config={"effort": settings.effort},
            betas=[FALLBACK_BETA],
            fallbacks="default",  # on a refusal the API re-runs the request on a fallback model
        )
        latency_ms = int((time.perf_counter() - start) * 1000)
        if response.stop_reason == "refusal":
            raise RefusedError("model declined the request")
        text = "".join(b.text for b in response.content if b.type == "text")
        usage = response.usage
        served_by = getattr(response, "model", self.model)
        cost = cost_usd(served_by, usage.input_tokens, usage.output_tokens)
        self.budget.add(cost)
        result = LLMResult(text, served_by, usage.input_tokens, usage.output_tokens, cost, latency_ms)
        log_llm_call(prompt_version=prompt_version, stop_reason=response.stop_reason, **result.__dict__)
        return result
