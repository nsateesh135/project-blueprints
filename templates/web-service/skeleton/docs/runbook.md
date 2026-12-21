# Runbook — {{project_name}}

## Service summary
- Owner:
- Runs on: Cloud Run `{{project_slug}}` (GCP) / ECS service `{{project_slug}}` (AWS)
- Database: Cloud SQL / RDS Postgres
- Dashboards & logs:
- Alerts go to:

## Deploy
Merge to `main` → GitHub Actions `deploy`: build → staging (migrate, deploy, smoke test) → approve → prod.

## Rollback
GCP (Cloud Run keeps old revisions):
```bash
gcloud run revisions list --service {{project_slug}} --region REGION
gcloud run services update-traffic {{project_slug}} --region REGION --to-revisions PREVIOUS_REVISION=100
```
AWS (ECS circuit breaker rolls back failed deploys automatically; manual):
```bash
aws ecs update-service --cluster CLUSTER --service {{project_slug}} --task-definition {{project_slug}}:PREVIOUS
```
Migrations: only roll back schema with `alembic downgrade -1` if the old code can't run on the new schema —
prefer additive (expand/contract) migrations so code rollback never needs a schema rollback.

## Common failures
| Symptom | Likely cause | Fix |
|---|---|---|
| /ready 500 | DB unreachable / bad DATABASE_URL secret | check Cloud SQL connector / security groups, secret version |
| 5xx spike after deploy | bad release | roll back (above) |
| Deploy stuck at migrate | lock or failing migration | check migrate job logs, fix forward |

## Secrets & access
DATABASE_URL and API_KEY live in Secret Manager / Secrets Manager; rotate by adding a new version and redeploying.
