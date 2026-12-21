import pytest

from {{project_slug}}.guardrails import GuardrailError, redact_pii, validate_input


def test_rejects_empty_and_too_long():
    with pytest.raises(GuardrailError):
        validate_input("   ")
    with pytest.raises(GuardrailError):
        validate_input("x" * 100_000)


def test_redacts_email_and_phone():
    out = redact_pii("mail a.b@example.com or call +44 20 7946 0958")
    assert "[EMAIL]" in out and "[PHONE]" in out and "example.com" not in out
