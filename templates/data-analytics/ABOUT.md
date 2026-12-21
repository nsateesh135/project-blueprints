# Data Analytics blueprint

For: analyses, ad-hoc investigations, recurring reports and dashboards — the deliverable is an answer or a view,
not a pipeline. Examples: BigQuery advanced analysis, Looker SDK exploration, a marketing attribution study.
(Building warehouse models is the analytics-engineering blueprint; moving data is data-engineering.)

## Layout it adds on top of base
```text
README.md                 question → TL;DR → findings → assumptions/limitations → recommendations
notebooks/01_explore.ipynb, 02_analysis.ipynb   numbered in run order, outputs stripped (nbstripout)
sql/01_events.sql         queries as files
src/<pkg>/data.py         load sample / read sql / run query
src/<pkg>/metrics.py      metric formulas (tested; mirrors docs/metrics.md)
src/<pkg>/plotting.py     consistent figures saved to reports/figures/
data/sample/ + data/README.md   tiny sample + data dictionary (real data never in git)
reports/                  rendered output (make report)
docs/metrics.md, docs/dashboard_spec.md
.devcontainer/            reproducible environment
.github/workflows/refresh.yml   scheduled re-run + failure issue
```

## What "stage" means here
| Stage | Meaning | You have |
|---|---|---|
| dev | exploring | question in README, notebooks numbered + stripped, helpers in src/, sample data |
| staging | ready to share / review | findings + assumptions written, metric tests, one-command re-run, peer review |
| prod | recurring report / live dashboard | metric definitions, dashboard spec, scheduled refresh, owner, alerts, access control |

Docker is optional here (devcontainer is enough). CI is recommended, not required.
