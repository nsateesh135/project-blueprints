"""The application logic: guardrails → retrieve → prompt → LLM."""

from .config import settings
from .guardrails import redact_pii, validate_input, wrap_untrusted
from .llm import LLM, LLMResult
from .prompts import load_prompt
from .rag.retriever import retrieve


def answer(question: str, llm: LLM) -> LLMResult:
    question = validate_input(question)
    docs = retrieve(question)
    context = "\n".join(f"[{d.id}] {d.text}" for d in docs)
    user = wrap_untrusted("context", context) + "\n" + wrap_untrusted("user_input", question)
    system = load_prompt("system", settings.prompt_version)
    result = llm.complete(system, user, prompt_version=settings.prompt_version)
    result.text = redact_pii(result.text)
    return result
