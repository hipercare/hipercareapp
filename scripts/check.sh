#!/bin/sh
set -eu

ROOT=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
cd "$ROOT"

pnpm format:check
pnpm lint
pnpm typecheck
pnpm test
pnpm build
uv run ruff check services scripts
uv run ruff format --check services scripts
uv run pytest
uv run python scripts/validate-contracts.py
uv run python scripts/validate-n8n-workflows.py
scripts/check-openapi.sh
uv run --package hipercare-core python services/core-api/manage.py makemigrations --check --dry-run
