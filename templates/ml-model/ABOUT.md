# ML model blueprint

For: tabular / classic ML (classification, regression, forecasting, churn, propensity, attribution models).
Deep learning fits too — swap the estimator, keep the layout.

## Layout it adds on top of base
```text
configs/params.yaml   data paths, features, hyperparameters, seed, metric thresholds
data/sample/          small committed sample; real data via DVC / warehouse snapshots
notebooks/            exploration only (outputs stripped)
src/<pkg>/            config.py, data.py, features.py, train.py, evaluate.py, predict.py, tracking.py
metrics/baseline.json naive + current-prod metrics to beat
monitoring/drift.py   PSI drift check for production inputs
dvc.yaml              reproducible pipeline stages
docs/model-card.md
overlays/gcp|aws →    .github/workflows/deploy.yml (train → gate → register → batch predict; weekly retrain)
```

## Stage ladder
| Stage | You have |
|---|---|
| dev | Docker, params.yaml, code out of notebooks, seeds, sample data |
| staging | experiment tracking, data versioning, baseline, pipeline tests, metric gate in CI |
| prod | model card, registry, serving path, CD, drift monitoring, retrain schedule, rollback |
