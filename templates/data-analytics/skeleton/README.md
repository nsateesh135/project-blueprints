# {{project_name}}

> {{description}}

## Question
The one business question this answers, who asked, and what decision it informs.

## TL;DR
- Answer in one sentence.
- The 2–3 numbers that matter.
- What we recommend.

## Context & stakeholders
| Role | Who |
|---|---|
| Requested by | |
| Decision owner | |
| Analyst | |

## Data
Sources, period covered, grain and filters. Details: [data/README.md](data/README.md).
Metric definitions: [docs/metrics.md](docs/metrics.md).

## Approach
1. Explore & check data quality — `notebooks/01_explore.ipynb`
2. Analysis — `notebooks/02_analysis.ipynb`

## Findings
1. Finding — evidence (figure/table link) — so what.

## Assumptions & limitations
- Assumption:
- Limitation (data coverage, bias, sample size):

## Recommendations & next steps
-

## Deliverables
- Report: `reports/` (`make report`)
- Dashboard: link — spec in [docs/dashboard_spec.md](docs/dashboard_spec.md)

## Getting started
```bash
make setup        # uv sync (incl. Jupyter), pre-commit hooks
make lab          # open JupyterLab
make report       # re-run every notebook top-to-bottom → reports/*.html
make test
```

## Project structure
```text
notebooks/   numbered, run in order (outputs stripped on commit)
sql/         queries
src/         helpers: data loading, metrics, plotting
data/sample/ small anonymised sample (real data is never committed)
reports/     rendered output and figures
docs/        metrics, dashboard spec, architecture, runbook
```
