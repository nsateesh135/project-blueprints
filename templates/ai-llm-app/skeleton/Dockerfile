FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PORT=8080
COPY --from=ghcr.io/astral-sh/uv:0.5 /uv /usr/local/bin/uv
WORKDIR /app

COPY pyproject.toml uv.lock* ./
RUN uv sync --frozen --no-dev --no-install-project || uv sync --no-dev --no-install-project

COPY src ./src
COPY prompts ./prompts
RUN uv sync --no-dev

RUN useradd --create-home app && chown -R app /app
USER app
EXPOSE 8080
CMD ["sh", "-c", "uv run --no-sync uvicorn {{project_slug}}.app:app --host 0.0.0.0 --port ${PORT}"]
