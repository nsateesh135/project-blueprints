# Stages: dev → staging → prod

Docker is enough while you develop. CI/CD, orchestration and alerting become necessary once something runs for real.
The blueprints spell that out as rules tagged with a stage, and the audit checks every rule up to the project's current stage.

## dev — "anyone can clone and run it"

Goal: reproducible on any laptop in under 10 minutes.

- README with setup + run commands
- `.gitignore`; nothing generated committed (`__pycache__`, `.DS_Store`, `*.db`, notebook checkpoints)
- No secrets committed; `.env.example` documents config
- Dependencies declared (pyproject + uv)
- Runs in Docker (data-engineering, web, AI, ML: must; analytics: should)
- Config from environment variables — no hard-coded project IDs, buckets, tables
- Sample / fixture data so you never need prod data locally

## staging — "every change is checked automatically"

Goal: a PR can't break main without someone noticing.

- Tests exist and CI runs lint + tests on every PR
- Lockfile committed
- pre-commit (ruff, gitleaks, nbstripout)
- Architecture doc + ADRs
- Template-specific quality gates:
  - data-engineering: transform unit tests, data-quality checks, schemas
  - analytics-engineering: dbt tests on every model, sqlfluff, CI build of modified models
  - ai-llm-app: eval suite with pass threshold in CI, prompt-injection tests
  - ml-model: training-pipeline tests, metric thresholds vs. baseline
  - web-service / serverless: API/handler tests with sample events, image build in CI

## prod — "someone can operate it at 3am"

Goal: it deploys itself, tells you when it breaks, and can be rolled back.

- CD pipeline (merge/tag → build → deploy), ideally with a staging step and manual approval for prod
- Infrastructure as code with remote state
- Orchestration with retries (DAGs, schedulers, event triggers) — not cron on a laptop
- Monitoring + alerting on failures, latency, cost, data freshness, drift
- Runbook: deploy, rollback, common failures, backfills
- Secrets from a secret manager; least-privilege service accounts
- Branch protection, CODEOWNERS, CHANGELOG / versioned releases

## Moving up a stage

1. `python3 bp.py audit <repo> --stage <next>` — see the gap.
2. Fix MUST items (skeleton files are the starting point: `bp.py new <template> <repo> --existing` adds only missing ones).
3. Bump `stage` in `.blueprint.toml`.
4. Anything you deliberately skip goes under `[waivers]` with a reason, so the audit stops nagging and the reason is recorded.
