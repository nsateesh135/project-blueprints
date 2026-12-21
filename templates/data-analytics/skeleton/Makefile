.PHONY: setup lab lint fmt test report audit

setup:            ## install deps (incl. Jupyter) and git hooks
	uv sync --all-groups
	uv run pre-commit install

lab:              ## open JupyterLab
	uv run jupyter lab

lint:
	uv run ruff check .
	uv run ruff format --check .

fmt:
	uv run ruff check --fix .
	uv run ruff format .

test:
	uv run pytest

report:           ## execute every notebook top-to-bottom and render HTML into reports/
	uv run jupyter nbconvert --to html --execute notebooks/*.ipynb --output-dir reports/

audit:
	python3 $${BLUEPRINTS:-$$HOME/Desktop/Github/project-blueprints}/bp.py audit .
