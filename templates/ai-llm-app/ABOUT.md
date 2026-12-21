# AI / LLM application blueprint

For: chat assistants, RAG over documents, extraction/classification with an LLM, tool-using agents.

## Layout it adds on top of base
```text
prompts/              system.v1.md … versioned prompt files
src/<pkg>/            config.py, llm.py (thin client wrapper: retries, cost, fallback),
                      prompts.py, guardrails.py, observability.py, rag/, tools/, app.py (FastAPI), cli.py
evals/                golden.jsonl + run_evals.py (pass threshold) — runs in CI
tests/                unit tests with a fake LLM client, prompt-injection tests
docs/model-card.md    intended use, limits, data handling
Dockerfile, .dockerignore, docker-compose.yml
overlays/gcp|aws →    .github/workflows/deploy.yml (Cloud Run / ECS Fargate, key from secret manager)
```

## Stage ladder
| Stage | You have |
|---|---|
| dev | Docker, prompts as files, model ID in config, one LLM wrapper, a few sample inputs |
| staging | golden eval set + runner with threshold, evals in CI, guardrails, injection tests, cost + tracing |
| prod | CD, fallback model, spend limits, model card, monitoring of latency/cost/quality, feedback loop |

## Defaults
- Anthropic Python SDK, model `claude-opus-5-5` with server-side refusal fallbacks (`fallbacks="default"`).
  The wrapper is the only file that imports the SDK, so swapping provider touches one file.
- Thinking is adaptive by default on this model; depth is controlled with `output_config.effort` (`LLM_EFFORT`).
- Local credentials: `ant auth login` (or set `ANTHROPIC_API_KEY`). Deployed: key in Secret Manager / Secrets Manager.
