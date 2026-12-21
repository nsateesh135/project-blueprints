FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PORT=8080
COPY --from=ghcr.io/astral-sh/uv:0.5 /uv /usr/local/bin/uv
WORKDIR /app

COPY pyproject.toml uv.lock* ./
RUN uv sync --frozen --no-dev --no-install-project || uv sync --no-dev --no-install-project

COPY src ./src
COPY alembic.ini ./
COPY migrations ./migrations
RUN uv sync --no-dev

RUN useradd --create-home app && chown -R app /app
USER app
EXPOSE 8080
# shell form so $PORT (set by Cloud Run) is expanded
CMD exec uv run --no-sync uvicorn {{project_slug}}.main:app --host 0.0.0.0 --port $PORT
