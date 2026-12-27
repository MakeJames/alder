set dotenv-load := true
set dotenv-path := ".env"
set dotenv-override := false

dev:
    uv run python -m alder.web --reload

serve:
    uv run python -m alder.web

scheduler:
    uv run python -m alder.scheduler

scheduler-once:
    uv run python -m alder.scheduler --once

setup-ci:
    uv sync --locked --all-groups
    npm ci

setup: setup-ci
    if [ ! -f .env ]; then cp .env.example .env; fi
    pre-commit install

check: check-python check-web

clean:
    rm -rf .mypy_cache .pytest_cache .ruff_cache
    uv run pyclean ./ --debris --folders

check-python:
    uv run ruff format --check .
    uv run ruff check .
    uv run ruff check --select I .
    uv run mypy src/

check-web:
    ./node_modules/.bin/eslint \
        --max-warnings=0 \
        --ignore-pattern="**/*.min.js" \
        --ignore-pattern="**/node_modules/**" \
        --ignore-pattern="**/.venv/**" \
        ./

format:
    uv run ruff check --select I --fix .
    uv run ruff format .

test:
    uv run pytest

verify: check test
