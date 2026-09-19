#!/bin/sh
set -eu

ROOT=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
python3 -I -B "$ROOT/scripts/conda_runtime.py" --check-runtime
cd "$ROOT"
mkdir -p .cache
export TMPDIR="$ROOT/.cache"

python3 scripts/check-m00-readiness.py
python3 -m unittest discover -s scripts/tests -p 'test_*.py'

python3 scripts/validate-publication.py
python3 scripts/check-publication-candidates.py
python3 scripts/check-open-source-boundaries.py

pnpm format:check
pnpm lint
pnpm typecheck
pnpm test
pnpm build
uv run python -m ruff check services scripts packages/pydantic-djmodel packages/pipeline-sdk packages/operations-kit projects/ehrfire extensions
uv run python -m ruff format --check services scripts packages/pydantic-djmodel packages/pipeline-sdk packages/operations-kit projects/ehrfire extensions
uv run python -m pytest
uv run --package hipercare-ai-worker python -m pytest -c services/pipeline/worker/pyproject.toml services/pipeline/worker/tests
uv run --package ehrfire-access --group test python -m pytest -c extensions/ehrfire_access/pyproject.toml services/ehrfire/tests extensions/ehrfire_access/tests extensions/hipercare_access_policies/tests
uv run --package pydantic-djmodel --group test python -c "import hypothesis"
uv run --package pydantic-djmodel --group test python -m pytest \
  -c packages/pydantic-djmodel/pyproject.toml packages/pydantic-djmodel/tests
uv run --package ehrfire-fhir-r5 --group test python -m pytest \
  -c projects/ehrfire/packages/fhir-r5/pyproject.toml projects/ehrfire/packages/fhir-r5/tests
uv run --package ehrfire-fhir-r5 --extra generation python projects/ehrfire/packages/fhir-r5/scripts/generate_django_spike.py --diagnostic --check
uv run --package ehrfire-api --group test python -m pytest \
  -c projects/ehrfire/apps/api/pyproject.toml projects/ehrfire/apps/api/tests
uv run python scripts/validate-contracts.py
uv run python scripts/validate-n8n-workflows.py
uv run python scripts/check-open-source-boundaries.py
uv run python scripts/check-ehrfire-extraction.py
uv run python scripts/validate-fhir-package-lock.py
scripts/check-openapi.sh
uv run --package hipercare-core python services/pipeline/api/manage.py makemigrations --check --dry-run
uv run --package ehrfire-api python projects/ehrfire/apps/api/manage.py makemigrations --check --dry-run
uv run --package ehrfire-api python projects/ehrfire/scripts/generate-event-schema.py --check
uv run --package ehrfire-api python projects/ehrfire/scripts/generate-support-matrix.py --check
uv run --package ehrfire-api python projects/ehrfire/scripts/generate-api-contracts.py --check
uv run --package ehrfire-client python -m pytest -c projects/ehrfire/packages/client/pyproject.toml projects/ehrfire/packages/client/tests

uv run --package pipeline-sdk python -m pytest -c packages/pipeline-sdk/pyproject.toml packages/pipeline-sdk/tests
uv run python scripts/generate-pipeline-client.py --check

uv run --package ehrfire-security python -m pytest -c projects/ehrfire/packages/security/pyproject.toml projects/ehrfire/packages/security/tests
uv run --package hipercare-operations-kit python -m pytest -c packages/operations-kit/pyproject.toml packages/operations-kit/tests
