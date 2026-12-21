# {{project_name}}

> {{description}}

## Problem
**Prediction target:** what is predicted, at what grain, how often.
**Decision it supports:** who acts on the prediction and how.
**Success metric:** business metric + model metric (and the baseline to beat).

## Approach
```mermaid
flowchart LR
    D[(Training data<br/>snapshot)] --> F[features.py] --> T[train.py] --> E{evaluate.py<br/>beats baseline?}
    E -- yes --> R[(Model registry)] --> P[predict.py<br/>batch / endpoint]
    P --> M[monitoring/drift.py]
```

## Data
| Source | Snapshot / version | Rows | Label definition |
|---|---|---|---|
| | | | |

## Results
| Model | Metric | Value | Data version | Run |
|---|---|---|---|---|
| Baseline (majority class) | | | | |
| Current | | | | |

See [`metrics/baseline.json`](metrics/baseline.json) and [docs/model-card.md](docs/model-card.md).

## Getting started
```bash
make setup
make train          # trains on data/sample with configs/params.yaml
make evaluate       # fails if metrics are below the thresholds in params.yaml
make predict        # batch predictions to data/predictions/
```

## Experiments
Tracked in MLflow (`MLFLOW_TRACKING_URI`, defaults to local ./mlruns). Notebooks in `notebooks/` are exploration only.

## Deployment & monitoring
Train → gate → register → batch predict via `.github/workflows/deploy.yml` (weekly). Drift: `monitoring/drift.py`.
Rollback: [docs/runbook.md](docs/runbook.md).
