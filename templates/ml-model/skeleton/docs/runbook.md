# Runbook — {{project_name}}

## Service summary
- Owner:
- Registry model name: `{{project_slug}}`
- Training schedule: weekly (deploy.yml)
- Prediction output:
- Dashboards & alerts (drift, job failures):

## Deploy a new model
Merge to main → workflow trains, evaluates against thresholds, registers a new model version, runs batch predict.

## Roll back to the previous model version
1. Find the previous version in the registry (MLflow / Vertex AI Model Registry / SageMaker).
2. Point serving at it (set `MODEL_VERSION` / alias `champion` to the previous version).
3. Re-run batch prediction for affected dates.

## Drift alert
1. Check `monitoring/drift.py` output per feature.
2. Upstream data change? fix the source. Real population shift? retrain on recent data.

## Common failures
| Symptom | Likely cause | Fix |
|---|---|---|
| Metric gate fails | data change / label leak fixed | compare data versions |
