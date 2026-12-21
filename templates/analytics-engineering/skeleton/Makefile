.PHONY: setup deps build run test lint fmt freshness docs clean audit

-include .env
export
DBT_PROFILES_DIR ?= profiles

setup:            ## install deps, git hooks and dbt packages
	uv sync
	uv run pre-commit install
	uv run dbt deps

deps:
	uv run dbt deps

build:            ## run + test everything in your dev schema
	uv run dbt build

run:
	uv run dbt run

test:             ## structure checks + dbt tests
	uv run pytest
	uv run dbt test

lint:
	uv run ruff check .
	uv run sqlfluff lint models

fmt:
	uv run sqlfluff fix models
	uv run ruff format .

freshness:
	uv run dbt source freshness

docs:
	uv run dbt docs generate
	uv run dbt docs serve

clean:
	uv run dbt clean

audit:
	python3 $${BLUEPRINTS:-$$HOME/Desktop/Github/project-blueprints}/bp.py audit .
