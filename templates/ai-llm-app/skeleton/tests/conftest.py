from types import SimpleNamespace

import pytest

from {{project_slug}}.llm import LLM, Budget


class FakeMessages:
    def __init__(self, reply="ok [doc-1]", stop_reason="end_turn"):
        self.reply, self.stop_reason, self.calls = reply, stop_reason, []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        return SimpleNamespace(
            content=[SimpleNamespace(type="text", text=self.reply)],
            stop_reason=self.stop_reason,
            model=kwargs["model"],
            usage=SimpleNamespace(input_tokens=100, output_tokens=50),
        )


class FakeClient:
    def __init__(self, **kw):
        self.beta = SimpleNamespace(messages=FakeMessages(**kw))


@pytest.fixture
def fake_client():
    return FakeClient()


@pytest.fixture
def make_llm():
    def _make(budget_usd=1.0, **client_kw):
        return LLM(client=FakeClient(**client_kw), model="claude-opus-5-5", budget=Budget(budget_usd))

    return _make


@pytest.fixture
def llm(fake_client):
    return LLM(client=fake_client, model="claude-opus-5-5", budget=Budget(1.0))
