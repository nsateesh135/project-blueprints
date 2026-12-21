# {{project_name}}

> {{description}}

## Overview
**Users & task:** who asks what, and what a good answer looks like.
**Approach:** single call / RAG / tool-using agent — and why that tier is enough.

## Architecture
```mermaid
flowchart LR
    U[User] --> API[FastAPI / CLI]
    API --> G[Guardrails]
    G --> R[Retriever<br/>rag/]
    R --> L[LLM wrapper<br/>llm.py]
    L --> M[(Claude API)]
    L --> O[Logs / traces / cost]
```
Details: [docs/architecture.md](docs/architecture.md)

## Getting started
```bash
cp .env.example .env
ant auth login          # or set ANTHROPIC_API_KEY in .env
make setup
make test               # no API calls — uses a fake client
make run                # FastAPI on http://localhost:8080
make evals              # runs the golden set against the real model (costs tokens)
```

## Configuration
| Variable | Description |
|---|---|
| `LLM_MODEL` | primary model ID (default `claude-opus-5-5`) |
| `LLM_EFFORT` | low / medium / high |
| `LLM_MAX_TOKENS` | per-response cap |
| `MAX_COST_USD_PER_DAY` | hard daily spend limit enforced by the wrapper |
| `PROMPT_VERSION` | which `prompts/system.<version>.md` to use |

## Prompts
Prompts live in [`prompts/`](prompts/). Never edit a released version in place — add `v2`, run evals, switch `PROMPT_VERSION`.

## Evals
| Set | Cases | Metric | Threshold | Last score |
|---|---|---|---|---|
| `evals/golden.jsonl` | | must-include / must-not-include | 0.9 | |

## Safety & data
Guardrails, PII handling, what is logged and for how long — see [docs/model-card.md](docs/model-card.md).

## Cost
Expected tokens per request, cost per 1k requests, daily limit.

## Deployment
CI → container → Cloud Run / ECS. Operations: [docs/runbook.md](docs/runbook.md).
