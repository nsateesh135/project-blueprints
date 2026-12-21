FROM python:3.12-slim AS base
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY --from=ghcr.io/astral-sh/uv:0.5 /uv /usr/local/bin/uv
WORKDIR /app

COPY pyproject.toml uv.lock* ./
RUN uv sync --frozen --no-dev --no-install-project || uv sync --no-dev --no-install-project

COPY src ./src
RUN uv sync --no-dev

RUN useradd --create-home app && chown -R app /app
USER app
ENTRYPOINT ["uv", "run", "--no-sync", "python", "-m", "{{project_slug}}.pipeline"]
