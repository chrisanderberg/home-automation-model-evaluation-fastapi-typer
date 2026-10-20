.PHONY: sync test run cli-help migrate

sync:
	uv sync --all-groups

test:
	uv run pytest

run:
	uv run uvicorn automation_model_evaluation.main:app --reload

cli-help:
	uv run ame --help

migrate:
	uv run alembic upgrade head
