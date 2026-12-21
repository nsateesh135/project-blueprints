# Serverless function blueprint

For: small event-driven jobs — SFTP → BigQuery on a schedule, API extracts into S3, reacting to a file
landing in a bucket. Examples: serverless-bq-sftp-etl (Scheduler → Pub/Sub → Cloud Run function),
the Spotify Lambdas (EventBridge → Lambda → S3).

## Layout it adds on top of base
```text
functions/<pkg>/main.py   thin handler (from the cloud overlay): parse event → core.process()
src/<pkg>/                config.py, events.py (normalise Pub/Sub, GCS, EventBridge, S3), core.py (logic + idempotency)
tests/events/*.json       real trigger payloads; tests/test_events.py, test_core.py (+ test_handler.py per cloud)
scripts/invoke_local.py   run the logic against a fixture without any cloud tooling
overlays/gcp → functions-framework handler, Makefile (serve/package), terraform (function, Pub/Sub push sub + DLQ, scheduler, alerts), deploy.yml
overlays/aws → Lambda handler, Lambda container Dockerfile, Makefile, terraform (Lambda, EventBridge schedule, SQS DLQ, alarms), deploy.yml
```

## Stage ladder
| Stage | You have |
|---|---|
| dev | handler per function, logic in src/, config from env, event fixtures, local invocation |
| staging | handler/parser tests on fixtures, idempotency, reproducible package, CI |
| prod | Terraform, CD, DLQ + retry policy, timeout/memory/max instances, alerts, own service account |

## Several functions?
Add `functions/<other>/main.py` per function; they share `src/<pkg>/`. Duplicate the Terraform function
block per function (or make it a module).
