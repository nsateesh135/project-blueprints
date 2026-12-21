.PHONY: setup lint fmt test run audit

setup:            ## install deps and git hooks
	uv sync
	uv run pre-commit install

lint:             ## static checks
	uv run ruff check .
	uv run ruff format --check .

fmt:              ## auto-format
	uv run ruff check --fix .
	uv run ruff format .

test:             ## run tests
	uv run pytest

run:              ## run locally (templates override this)
	@echo "define 'run' for this project"

audit:            ## check this repo against its blueprint (BLUEPRINTS = path to the blueprints repo)
	python3 $${BLUEPRINTS:-$$HOME/Desktop/Github/project-blueprints}/bp.py audit .
