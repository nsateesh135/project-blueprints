.PHONY: setup lint fmt test run run-local build migrate migration audit

IMAGE ?= {{project_slug}}:dev

setup:
	uv sync
	uv run pre-commit install

lint:
	uv run ruff check .
	uv run ruff format --check .

fmt:
	uv run ruff check --fix .
	uv run ruff format .

test:
	uv run pytest

build:
	docker build -t $(IMAGE) .

run:              ## postgres + migrations + api on :8080
	docker compose up --build

run-local:        ## api with reload, against DATABASE_URL from .env
	uv run uvicorn {{project_slug}}.main:app --reload --port 8080

migrate:
	uv run alembic upgrade head

migration:        ## make migration m="message"
	uv run alembic revision --autogenerate -m "$(m)"

audit:
	python3 $${BLUEPRINTS:-$$HOME/Desktop/Github/project-blueprints}/bp.py audit .
