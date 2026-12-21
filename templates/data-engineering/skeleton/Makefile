.PHONY: setup lint fmt test run build audit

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

build:            ## build the container image
	docker build -t $(IMAGE) .

run:              ## run the pipeline in Docker against local/sample config
	docker compose up --build --abort-on-container-exit pipeline

run-local:        ## run without Docker
	uv run python -m {{project_slug}}.pipeline

audit:
	python3 $${BLUEPRINTS:-$$HOME/Desktop/Github/project-blueprints}/bp.py audit .
