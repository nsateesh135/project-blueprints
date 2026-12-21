---
name: project-blueprints
description: The user's project templates and production-readiness checks (~/Desktop/Github/project-blueprints). Use when starting ANY new project or repo (data engineering, dbt, analytics, AI/LLM app, ML model, web API, serverless function), when scaffolding or restructuring a repo, when asked "what's missing", "is this ready for prod", or before deploying, scheduling, sharing or "going live" with a project. Also use at the start of substantial work in a repo that has a .blueprint.toml.
---

# Project blueprints

Templates + rules live in `~/Desktop/Github/project-blueprints` (`$BP`). CLI: `python3 $BP/bp.py`.
Full agent instructions: `$BP/AGENTS.md` — read it the first time this skill is used in a session.

## New project
1. Pick the template (`python3 $BP/bp.py list`); ask only if it's genuinely ambiguous (one question + recommendation).
2. Cloud defaults to `gcp`; use `aws` if the user says so.
3. `python3 $BP/bp.py new <template> <dir> --name "<Name>" --description "<one line>" --cloud <gcp|aws>`
4. Tailor README overview + `.env.example`; remove skeleton parts that don't apply and say which.

## Existing project
1. `.blueprint.toml` gives template + stage. If missing: `bp.py detect .`, then offer `bp.py new <template> . --existing`.
2. `python3 $BP/bp.py audit . --json` — keep the MUST gaps in mind; don't paste the whole report.
3. Raise gaps at the right moment:
   - deploy / prod / schedule / share mentioned → `bp.py audit . --stage <next stage>` and list the MUST gaps with fixes
   - a change touches a gap → fix it in the same change
   - end of a task → one line summary of open MUST gaps, offer to fix
4. Never change `stage` or add `[waivers]` without the user's agreement; store their reason in the waiver.
5. Copy fixes from `$BP/templates/<template>/skeleton/` or `overlays/<cloud>/` rather than inventing new layouts.
