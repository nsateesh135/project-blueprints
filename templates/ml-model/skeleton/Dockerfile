FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY --from=ghcr.io/astral-sh/uv:0.5 /uv /usr/local/bin/uv
WORKDIR /app

COPY pyproject.toml uv.lock* ./
RUN uv sync --frozen --no-dev --extra tracking --no-install-project \
 || uv sync --no-dev --extra tracking --no-install-project

COPY src ./src
COPY configs ./configs
RUN uv sync --no-dev --extra tracking

RUN useradd --create-home app && chown -R app /app
USER app
# default: train; override CMD for predict, e.g. ["-m", "{{project_slug}}.predict", "configs/params.yaml"]
ENTRYPOINT ["uv", "run", "--no-sync", "python"]
CMD ["-m", "{{project_slug}}.train", "configs/params.yaml"]
