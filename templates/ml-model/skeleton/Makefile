.PHONY: setup lint fmt test train evaluate predict build audit

IMAGE ?= {{project_slug}}:dev
PARAMS ?= configs/params.yaml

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

train:            ## train with $(PARAMS); writes models/model.joblib + metrics/latest.json
	uv run python -m {{project_slug}}.train $(PARAMS)

evaluate:         ## exit 1 if metrics are below thresholds
	uv run python -m {{project_slug}}.evaluate $(PARAMS)

predict:
	uv run python -m {{project_slug}}.predict $(PARAMS)

build:
	docker build -t $(IMAGE) .

train-docker:     ## reproducible training in the container
	docker run --rm -v $(PWD)/data:/app/data -v $(PWD)/models:/app/models -v $(PWD)/metrics:/app/metrics $(IMAGE)

audit:
	python3 $${BLUEPRINTS:-$$HOME/Desktop/Github/project-blueprints}/bp.py audit .
