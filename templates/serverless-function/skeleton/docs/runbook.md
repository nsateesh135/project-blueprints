# Runbook — {{project_name}}

## Service summary
- Owner:
- Functions & triggers: see README
- Logs: Cloud Logging (`resource.type="cloud_run_revision"`) / CloudWatch `/aws/lambda/{{project_slug}}`
- Alerts go to:

## Deploy
Merge to `main` → `.github/workflows/deploy.yml` (package → terraform apply).

## Rollback
Re-run the deploy workflow for the previous commit (`workflow_dispatch` on that SHA), or:
- GCP: `gcloud run services update-traffic {{project_slug}} --to-revisions PREVIOUS=100 --region REGION`
- AWS: point the alias / redeploy the previous image tag.

## Dead-letter queue — inspect & replay
- GCP: `gcloud pubsub subscriptions pull {{project_slug}}-dlq-sub --limit 10` ; fix, then republish to the main topic.
- AWS: SQS console → `{{project_slug}}-dlq` → inspect; replay with `aws lambda invoke --payload file://msg.json`.
Processing is idempotent by event id, so replaying a message that partly succeeded is safe.

## Common failures
| Symptom | Likely cause | Fix |
|---|---|---|
| DLQ growing | bad payload or downstream outage | inspect message, fix, replay |
| Timeouts | work too big for one invocation | raise timeout or split into a job |
| Permission denied | SA/role missing a grant | add the specific role in terraform |
