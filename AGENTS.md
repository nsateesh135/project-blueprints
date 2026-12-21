# Instructions for coding agents

This repo holds project templates ("blueprints") and `bp.py`, which scaffolds and audits projects against them.
Path on this machine: `~/Desktop/Github/project-blueprints` (referred to as `$BP` below).

## When the user starts a new project

1. Work out the project type from the request. Map it to a template (`python3 $BP/bp.py list`):
   pipelines/ETL → `data-engineering` · dbt → `analytics-engineering` · notebooks/analysis/dashboards → `data-analytics` ·
   LLM/agents/RAG → `ai-llm-app` · train/serve a model → `ml-model` · API/web app → `web-service` ·
   event-triggered function → `serverless-function`.
   If two fit (e.g. an API that serves an ML model), pick the one that matches what gets deployed and mention the other's ABOUT.md.
   If it's genuinely unclear, ask — one question, with your recommendation.
2. Ask (or infer) the cloud: `gcp` (user's default) or `aws`.
3. `python3 $BP/bp.py new <template> <dir> --name "<Name>" --description "<one line>" --cloud <cloud>`
4. Fill in the README overview and `.env.example` for what's actually being built; delete skeleton parts that clearly don't apply
   (e.g. `dags/` when using Cloud Scheduler) and say so.

## When working in an existing project

1. If it has `.blueprint.toml`, that's the template and stage. Otherwise run `python3 $BP/bp.py detect .`, and offer to pin it
   by running `bp.py new <template> . --existing` (adds only missing files, never overwrites).
2. Run `python3 $BP/bp.py audit . --json` once near the start of substantial work. Don't dump it at the user —
   remember the MUST gaps and bring them up at the right moment:
   - user mentions deploying, sharing, prod, scheduling, "going live" → audit at the next stage and list MUST gaps
   - you're adding a feature that touches a gap (e.g. new pipeline step with no tests) → fix it as part of the work
   - finishing a task → one line: "Blueprint: N must-fix gaps for <stage> (e.g. X, Y). Want me to address them?"
3. Never bump `stage` or add `[waivers]` without the user agreeing. Record the user's reason in the waiver.
4. Prefer copying from `$BP/templates/<template>/skeleton` (or `overlays/<cloud>`) over writing from scratch, so projects stay consistent.

## When changing this repo

- Rule format is documented at the top of `templates/_base/template.toml`. Every rule needs `why` and `fix`.
- Keep `bp.py` stdlib-only.
- `python3 -m pytest tests` must pass — it scaffolds every template and requires a fresh scaffold to pass its own prod audit
  (manual checks aside).
