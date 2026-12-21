"""HTTP entry point: uvicorn {{project_slug}}.app:app"""

import logging

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel

from .guardrails import GuardrailError
from .llm import LLM, BudgetExceeded, RefusedError
from .service import answer

logging.basicConfig(level=logging.INFO)
app = FastAPI(title="{{project_name}}")
_llm: LLM | None = None


def get_llm() -> LLM:
    global _llm
    if _llm is None:
        _llm = LLM()
    return _llm


class Ask(BaseModel):
    question: str


@app.get("/healthz")
def healthz() -> dict:
    return {"status": "ok"}


@app.post("/ask")
def ask(body: Ask, llm: LLM = Depends(get_llm)) -> dict:  # noqa: B008
    try:
        r = answer(body.question, llm)
    except GuardrailError as e:
        raise HTTPException(400, str(e)) from e
    except BudgetExceeded as e:
        raise HTTPException(429, str(e)) from e
    except RefusedError as e:
        raise HTTPException(422, str(e)) from e
    return {"answer": r.text, "model": r.model, "cost_usd": round(r.cost_usd, 6)}
