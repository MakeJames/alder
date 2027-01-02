set dotenv-load := true
set dotenv-path := ".env"
set dotenv-override := false

dev:
    #!/usr/bin/env bash
    set -euo pipefail

    uv sync --locked --all-groups

    pids=()

    cleanup() {
        if ((${#pids[@]})); then
            kill -TERM "${pids[@]}" 2>/dev/null || true
            wait "${pids[@]}" 2>/dev/null || true
        fi
    }

    trap cleanup EXIT
    trap 'exit 130' INT
    trap 'exit 143' TERM

    uv run --no-sync python -m alder.web --reload &
    pids+=("$!")

    uv run --no-sync python -m alder.scheduler &
    pids+=("$!")

    wait -n "${pids[@]}"

dev-scheduler:
    uv run python -m alder.scheduler

dev-web:
    uv run python -m alder.web --reload

serve:
    uv run python -m alder.web

evaluate:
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

test-integration:
    uv run --locked --all-groups pytest -o addopts= -m integration --strict-markers tests/integration

verify: check test
