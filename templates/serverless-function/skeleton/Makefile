.PHONY: setup lint fmt test invoke audit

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

EVENT ?= tests/events/pubsub.json
invoke:           ## run the business logic on a fixture event (no cloud tooling)
	uv run python scripts/invoke_local.py $(EVENT)

audit:
	python3 $${BLUEPRINTS:-$$HOME/Desktop/Github/project-blueprints}/bp.py audit .
