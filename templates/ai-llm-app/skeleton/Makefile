.PHONY: setup lint fmt test run evals build audit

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

test:             ## unit tests, no API calls
	uv run pytest

evals:            ## golden-set evals against the real model (costs tokens)
	uv run python evals/run_evals.py

build:
	docker build -t $(IMAGE) .

run:              ## API in Docker on :8080
	docker compose up --build

run-local:
	uv run uvicorn {{project_slug}}.app:app --reload --port 8080

audit:
	python3 $${BLUEPRINTS:-$$HOME/Desktop/Github/project-blueprints}/bp.py audit .
