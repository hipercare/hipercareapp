#!/bin/sh
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
cd "$ROOT"
# Do not inherit private package indexes or source injection into public-only builds.
python3 - <<'PY_ENV'
import os
if any(os.getenv(key) for key in (
    "UV_INDEX", "UV_DEFAULT_INDEX", "UV_INDEX_URL", "UV_EXTRA_INDEX_URL", "UV_FIND_LINKS",
    "UV_CONFIG_FILE", "UV_ENV_FILE", "PIP_INDEX_URL", "PIP_EXTRA_INDEX_URL", "PIP_FIND_LINKS",
    "EHRFIRE_DATABASE_URL", "HIPERCARE_DATABASE_URL", "EHRFIRE_TEST_DATABASE_URL",
    "HIPERCARE_TEST_DATABASE_URL", "EHRFIRE_SECURITY_TEST_DATABASE_URL", "DJANGO_SECRET_KEY",
    "CELERY_BROKER_URL", "REDIS_URL",
)):
    raise SystemExit("Refusing inherited service or package-index/configuration overrides")
PY_ENV
TEMP=$(python3 - "$ROOT" <<'PY_COPY'
import sys
from pathlib import Path
root = Path(sys.argv[1])
sys.path.insert(0, str(root / "packages/operations-kit/src"))
from operations_kit.extraction import materialize, verify
path, _ = materialize(root, "access-evaluation")
verify(root, path)
print(path)
PY_COPY
)
# TEMP is a newly generated owned rehearsal, never an operator-selected target.
trap 'rm -rf "$TEMP"' EXIT INT TERM
cd "$TEMP"
unset PYTHONPATH DJANGO_SETTINGS_MODULE
for project in projects/ehrfire/packages/security projects/ehrfire/packages/client packages/pydantic-djmodel projects/ehrfire/packages/fhir-r5 projects/ehrfire/packages/ehrfire-core projects/ehrfire/apps/api extensions/ehrfire_access; do
  uv --no-config build --default-index https://pypi.org/simple --no-sources "$project" --out-dir "$TEMP/wheels"
done
python3 - "$ROOT" "$TEMP/wheels" <<'PY_WHEEL'
import sys
from pathlib import Path
root = Path(sys.argv[1])
sys.path.insert(0, str(root / "packages/operations-kit/src"))
from operations_kit.distributions import inspect_wheel
wheels = list(Path(sys.argv[2]).glob("*.whl"))
if len(wheels) != 7:
    raise SystemExit("Expected all seven independent Python distribution wheels")
for wheel in wheels:
    inspect_wheel(root, "access-evaluation", wheel)
PY_WHEEL
# The checked-in projection is bound to the exact FHIR policy dependency matrix.
# Constrain the independently built wheels to those reviewed inputs, without
# importing the private workspace lock or weakening stale-artifact checks.
python3 - <<'PY_CONSTRAINTS'
import json
from pathlib import Path

manifest = Path(
    "projects/ehrfire/packages/fhir-r5/src/ehrfire_fhir_r5/generated/manifest.json"
)
versions = json.loads(manifest.read_text())["source_metadata"]["policy"]["versions"]
names = ("fhir.resources", "fhir-core", "pydantic")
if set(versions) != set(names):
    raise SystemExit("Unexpected generated FHIR policy dependency matrix")
Path("fhir-projection-constraints.txt").write_text(
    "".join(f"{name}=={versions[name]}\n" for name in names)
)
PY_CONSTRAINTS
uv --no-config venv --python 3.14 "$TEMP/venv"
uv --no-config pip install --default-index https://pypi.org/simple --python "$TEMP/venv/bin/python" \
  --constraint "$TEMP/fhir-projection-constraints.txt" "$TEMP"/wheels/*.whl \
  'pytest>=8.4,<9' 'pytest-django>=4.11,<5' 'hypothesis>=6.140,<7'
"$TEMP/venv/bin/python" -m pytest -c projects/ehrfire/apps/api/pyproject.toml projects/ehrfire/apps/api/tests
DJANGO_SETTINGS_MODULE=ehrfire_api.settings_test "$TEMP/venv/bin/python" -m django makemigrations --check --dry-run
DJANGO_SETTINGS_MODULE=ehrfire_api.settings_test "$TEMP/venv/bin/python" -m django check
"$TEMP/venv/bin/python" -m pytest -c projects/ehrfire/packages/client/pyproject.toml projects/ehrfire/packages/client/tests
"$TEMP/venv/bin/python" -c 'import importlib.util as u; assert all(u.find_spec(m) is None for m in ("hipercare", "hipercare_core", "hipercare_ehrfire", "hipercare_access_policies"))'

"$TEMP/venv/bin/python" -m pytest -c extensions/ehrfire_access/pyproject.toml extensions/ehrfire_access/tests

"$TEMP/venv/bin/python" -m pytest -c projects/ehrfire/packages/security/pyproject.toml projects/ehrfire/packages/security/tests

"$TEMP/venv/bin/python" -m pytest -c packages/pydantic-djmodel/pyproject.toml packages/pydantic-djmodel/tests
"$TEMP/venv/bin/python" -m pytest -c projects/ehrfire/packages/fhir-r5/pyproject.toml projects/ehrfire/packages/fhir-r5/tests
"$TEMP/venv/bin/python" projects/ehrfire/scripts/generate-api-contracts.py --check
"$TEMP/venv/bin/python" projects/ehrfire/scripts/generate-event-schema.py --check
"$TEMP/venv/bin/python" projects/ehrfire/scripts/generate-support-matrix.py --check
DJANGO_SETTINGS_MODULE=access_test_settings PYTHONPATH="$TEMP/extensions/ehrfire_access/tests" "$TEMP/venv/bin/python" -m django makemigrations --check --dry-run
