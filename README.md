# project-blueprints

One repo, many project templates — plus the rules that say what each kind of project needs at **dev**, **staging** and **prod**.
Built so a coding agent (Claude Code) can scaffold a new project the right way and remind you what's missing as a project grows up.

```text
            ┌──────────── _base (every project) ────────────┐
            │ README, .gitignore, pre-commit, CI, ADRs,      │
            │ runbook, PR template, CLAUDE.md, CHANGELOG     │
            └───────────────────────┬────────────────────────┘
   ┌──────────────┬─────────────────┼──────────────┬──────────────┬──────────────┐
data-engineering  analytics-eng.   data-analytics  ai-llm-app     ml-model    web-service   serverless-function
```

## Templates

| Template | Use it for | Clouds |
|---|---|---|
| `data-engineering` | ETL/ELT pipelines: API/SFTP/DB → lake/warehouse | gcp, aws |
| `analytics-engineering` | dbt projects: staging → marts, tests, docs | gcp (BigQuery), snowflake |
| `data-analytics` | Analysis, notebooks, SQL, dashboards, reports | |
| `ai-llm-app` | LLM apps, agents, RAG — prompts, evals, guardrails | gcp, aws |
| `ml-model` | Train / evaluate / serve classic ML models | gcp, aws |
| `web-service` | APIs and web apps (FastAPI/Flask) with CI/CD | gcp, aws |
| `serverless-function` | Event-driven Cloud Run functions / Lambda | gcp, aws |

`python3 bp.py list` shows the live list. Each template's `ABOUT.md` explains its layout and stage ladder.

## The stage ladder

The core idea: what a project *needs* depends on how far it has gone. Rules are tagged with a stage, and stages are cumulative.

| Stage | Meaning | Typical requirements |
|---|---|---|
| **dev** | Anyone can clone and run it | README, .gitignore, no secrets/artefacts committed, deps declared, Docker, config from env |
| **staging** | Changes are checked automatically | tests, CI, lockfile, pre-commit, architecture doc, data-quality / evals |
| **prod** | Someone can operate it at 3am | CD pipeline, IaC, orchestration, alerting, runbook, secret manager, CODEOWNERS |

Details and rationale: [docs/stages.md](docs/stages.md).

## Usage

```bash
# start a new project
python3 bp.py new data-engineering ~/Desktop/Github/spotify-pipeline --name "Spotify Pipeline" --cloud aws

# bring an existing repo up to a template (adds only missing files, never overwrites)
python3 bp.py new web-service ~/Desktop/Github/help-desk-gcp-ci-cd --existing

# what kind of project is this?
python3 bp.py detect ~/Desktop/Github/some-repo

# what's missing before it can go to prod?
python3 bp.py audit ~/Desktop/Github/some-repo --stage prod

# printable checklist
python3 bp.py checklist ml-model --stage staging
```

Every scaffolded project gets a `.blueprint.toml`:

```toml
template = "data-engineering"
stage = "dev"            # raise to staging / prod as the project matures
cloud = "gcp"

[waivers]
"base.license" = "private internal repo"
```

`bp.py audit` reads it, checks every rule up to that stage, and prints what's missing with a fix for each.
`--json` gives machine-readable output for agents; `--strict` exits non-zero on MUST failures (for CI).

## How an agent uses it

- [`AGENTS.md`](AGENTS.md) — the instructions any coding agent follows in this repo and in projects built from it.
- [`agent/skill/SKILL.md`](agent/skill/SKILL.md) — a Claude Code skill. Symlink it into `~/.claude/skills/project-blueprints` and Claude uses the blueprints automatically when you start or work on a project.

## Repo layout

```text
bp.py                         CLI (Python 3.11+, stdlib only)
templates/
  _base/                      rules + files every project gets
    template.toml             rules (the rule format is documented at the top)
    skeleton/                 files copied into new projects
  <template>/
    ABOUT.md                  what it's for, layout, stage ladder (not copied)
    template.toml             detection signals + rules
    skeleton/                 files (override base files with the same path)
    overlays/gcp|aws/         cloud-specific files (deploy workflows, Terraform)
docs/stages.md                the dev → staging → prod model
agent/skill/SKILL.md          Claude Code skill
tests/                        tests for bp.py and for every template
```

## Adding or changing a template

1. Copy an existing template folder and rename it.
2. Edit `template.toml`: `[template.detect]` signals, then `[[rule]]` entries (id, stage, title, why, fix + a check).
3. Put files in `skeleton/`; placeholders are `{{project_name}}`, `{{project_slug}}`, `{{description}}`, `{{year}}`, `{{template}}`, `{{cloud}}`.
4. `python3 -m pytest tests` — it scaffolds every template and checks that a fresh scaffold passes its own prod audit.
