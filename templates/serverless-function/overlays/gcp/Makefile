.PHONY: setup lint fmt test invoke serve package audit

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

serve:            ## run the real handler on :8080; then: curl -X POST localhost:8080 -H 'content-type: application/json' -d @$(EVENT)
	uv run functions-framework --source functions/{{project_slug}}/main.py --target handler --port 8080

package:          ## build/: main.py + package + pinned requirements.txt (what Cloud Run functions deploys)
	rm -rf build && mkdir -p build
	cp functions/{{project_slug}}/main.py build/
	cp -r src/{{project_slug}} build/
	uv export --no-dev --no-hashes --no-emit-project --frozen > build/requirements.txt

audit:
	python3 $${BLUEPRINTS:-$$HOME/Desktop/Github/project-blueprints}/bp.py audit .
