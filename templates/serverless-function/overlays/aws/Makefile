.PHONY: setup lint fmt test invoke build serve local-invoke audit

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

EVENT ?= tests/events/eventbridge.json
invoke:           ## run the business logic on a fixture event (no cloud tooling)
	uv run python scripts/invoke_local.py $(EVENT)

build:
	docker build -t $(IMAGE) .

serve: build      ## Lambda runtime locally on :9000 (aws-lambda-rie built into the base image)
	docker run --rm -p 9000:8080 --env-file .env $(IMAGE)

local-invoke:     ## with `make serve` running in another terminal
	curl -s -XPOST localhost:9000/2015-03-31/functions/function/invocations -d @$(EVENT)

audit:
	python3 $${BLUEPRINTS:-$$HOME/Desktop/Github/project-blueprints}/bp.py audit .
