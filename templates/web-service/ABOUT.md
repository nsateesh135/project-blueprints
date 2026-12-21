# Web service blueprint

For: HTTP APIs and server-rendered web apps — e.g. the help-desk Flask app on Cloud Run.
FastAPI is the default; for Flask keep the same layout (app factory in main.py, blueprints in api/,
Flask-Migrate instead of Alembic directly, `app.test_client()` in tests).

## Layout it adds on top of base
```text
src/<pkg>/        main.py (app factory), settings.py, db.py, models.py, schemas.py,
                  logging_config.py, api/routes.py (health, ready, CRUD example, API-key auth)
migrations/       Alembic (alembic.ini at the root)
tests/            conftest.py (in-memory SQLite + dependency override), test_api.py
Dockerfile, .dockerignore, docker-compose.yml (api + postgres + migrate)
.github/workflows/ci.yml   lint/test + migrations against Postgres + image build
overlays/gcp → terraform/ (Cloud Run, Secret Manager, uptime check, alerts) + deploy.yml (staging → approval → prod)
overlays/aws → terraform/ (ECS Fargate, ALB, autoscaling, circuit-breaker rollback, alarms) + deploy.yml
```

## Stage ladder
| Stage | You have |
|---|---|
| dev | Dockerfile, compose with Postgres, settings from env, /health, JSON logs |
| staging | API tests via TestClient, Alembic migrations, CI builds the image, a staging env |
| prod | CD with staging → approved prod, migrations in the pipeline, autoscaling, uptime + 5xx alerts, secrets from a secret manager, auth, rollback |

## Typical choices
- GCP: Cloud Run + Cloud SQL (Postgres) + Secret Manager; deploy with GitHub Actions (here) or Cloud Build + Cloud Deploy (help-desk style — also satisfies the rules).
- AWS: ECS Fargate behind an ALB (here) or App Runner for simpler apps; RDS Postgres.
- Never commit `*.db` / `instance/` — use Postgres in compose and in-memory SQLite in tests.
