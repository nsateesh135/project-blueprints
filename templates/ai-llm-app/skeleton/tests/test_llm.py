import pytest

from {{project_slug}}.llm import BudgetExceeded, RefusedError, cost_usd


def test_complete_records_cost_and_uses_fallbacks(llm, fake_client):
    r = llm.complete("sys", "hi")
    assert r.text == "ok [doc-1]"
    assert r.cost_usd == pytest.approx(cost_usd("claude-opus-5-5", 100, 50))
    call = fake_client.beta.messages.calls[0]
    assert call["fallbacks"] == "default"


def test_budget_blocks_calls_once_spent(make_llm):
    with pytest.raises(BudgetExceeded):
        make_llm(budget_usd=0.0).complete("sys", "hi")


def test_refusal_raises(make_llm):
    with pytest.raises(RefusedError):
        make_llm(stop_reason="refusal").complete("sys", "hi")
