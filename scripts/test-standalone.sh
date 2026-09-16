#!/bin/sh
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
cd "$ROOT"
mkdir -p .cache
TEMP=$(mktemp -d "$ROOT/.cache/ehrfire-standalone.XXXXXXXX")
trap 'rm -rf "$TEMP"' EXIT INT TERM
python3 - "$TEMP" <<'PY'
import shutil
import sys
from pathlib import Path

target = Path(sys.argv[1])
inputs = {
    "projects/ehrfire": "source/ehrfire",
    "packages/pydantic-djmodel": "source/pydantic-djmodel",
    "extensions/ehrfire_access": "source/ehrfire-access",
}
for source, destination in inputs.items():
    shutil.copytree(source, target / destination, ignore=shutil.ignore_patterns(
        "__pycache__", ".pytest_cache", ".venv", "node_modules", "dist", "build", ".env", "*.sqlite3*"
    ))
# Explicit extracted workspace: never discover the enclosing private monorepo.
(target / "pyproject.toml").write_text('''[tool.uv.workspace]
members = ["source/pydantic-djmodel", "source/ehrfire/packages/fhir-r5",
 "source/ehrfire/packages/ehrfire-core", "source/ehrfire/packages/client", "source/ehrfire/packages/security", "source/ehrfire/apps/api", "source/ehrfire-access"]
''')
PY
cd "$TEMP"
unset PYTHONPATH DJANGO_SETTINGS_MODULE
for project in source/ehrfire/packages/security source/ehrfire/packages/client source/pydantic-djmodel source/ehrfire/packages/fhir-r5 source/ehrfire/packages/ehrfire-core source/ehrfire/apps/api source/ehrfire-access; do
  uv build --no-sources "$project" --out-dir "$TEMP/wheels"
done
python3 - "$TEMP/wheels" <<'PY_WHEEL'
import sys
from pathlib import Path
from zipfile import ZipFile

for wheel in Path(sys.argv[1]).glob("*.whl"):
    with ZipFile(wheel) as archive:
        for name in archive.namelist():
            if "/tests/" in name or "synthetic_backend" in name or "hipercare" in name:
                raise SystemExit(f"Private/test-only source leaked into {wheel.name}")
PY_WHEEL
uv venv --python 3.14 "$TEMP/venv"
uv pip install --python "$TEMP/venv/bin/python" "$TEMP"/wheels/*.whl \
  'pytest>=8.4,<9' 'pytest-django>=4.11,<5'
"$TEMP/venv/bin/python" -m pytest -c source/ehrfire/apps/api/pyproject.toml source/ehrfire/apps/api/tests
DJANGO_SETTINGS_MODULE=ehrfire_api.settings_test "$TEMP/venv/bin/python" -m django makemigrations --check --dry-run
DJANGO_SETTINGS_MODULE=ehrfire_api.settings_test "$TEMP/venv/bin/python" -m django check
"$TEMP/venv/bin/python" -m pytest -c source/ehrfire/packages/client/pyproject.toml source/ehrfire/packages/client/tests
"$TEMP/venv/bin/python" -c 'import importlib.util as u; assert all(u.find_spec(m) is None for m in ("hipercare", "hipercare_core", "hipercare_ehrfire", "hipercare_access_policies"))'

"$TEMP/venv/bin/python" -m pytest -c source/ehrfire-access/pyproject.toml source/ehrfire-access/tests

"$TEMP/venv/bin/python" -m pytest -c source/ehrfire/packages/security/pyproject.toml source/ehrfire/packages/security/tests
