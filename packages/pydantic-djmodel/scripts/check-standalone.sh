#!/bin/sh
# No Docker, retained database, external service, or private workspace dependency.
set -eu
PACKAGE=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
python3 - <<'PY_ENV'
import os
if any(os.getenv(key) for key in (
    "UV_INDEX", "UV_DEFAULT_INDEX", "UV_INDEX_URL", "UV_EXTRA_INDEX_URL", "UV_FIND_LINKS",
    "UV_CONFIG_FILE", "UV_ENV_FILE", "PIP_INDEX_URL", "PIP_EXTRA_INDEX_URL", "PIP_FIND_LINKS",
    "DJANGO_SETTINGS_MODULE", "EHRFIRE_DATABASE_URL", "HIPERCARE_DATABASE_URL",
    "EHRFIRE_TEST_DATABASE_URL", "HIPERCARE_TEST_DATABASE_URL", "DJANGO_SECRET_KEY",
)):
    raise SystemExit("Refusing inherited service or package-index/configuration overrides")
PY_ENV
TEMP_ROOT=${TMPDIR:-/tmp}
WORK=$(mktemp -d "$TEMP_ROOT/pydantic-djmodel-standalone.XXXXXXXX")
trap 'rm -rf "$WORK"' EXIT HUP INT TERM
mkdir "$WORK/package"
cp "$PACKAGE/pyproject.toml" "$PACKAGE/README.md" "$PACKAGE/LICENSE" "$PACKAGE/UPSTREAM.md" "$WORK/package/"
python3 - "$PACKAGE" "$WORK/package" <<'PYTHON'
import shutil
import sys
from pathlib import Path
source, target = map(Path, sys.argv[1:])
for directory in ("src", "tests"):
    shutil.copytree(source / directory, target / directory,
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".pytest_cache"))
PYTHON
# Bound resolution to this copy even when TMPDIR is inside another workspace.
printf '\n[tool.uv.workspace]\nmembers = []\n' >> "$WORK/package/pyproject.toml"
# Do not inherit source-path injection from a larger monorepo/diagnostic session.
unset PYTHONPATH DJANGO_SETTINGS_MODULE
cd "$WORK/package"
uv --no-config sync --default-index https://pypi.org/simple --group test
uv --no-config build --default-index https://pypi.org/simple --no-sources --out-dir "$WORK/dist"
# Replace the editable install with the independently built wheel.
uv --no-config pip uninstall --python .venv/bin/python pydantic-djmodel
uv --no-config pip install --default-index https://pypi.org/simple --python .venv/bin/python --no-deps "$WORK"/dist/*.whl
.venv/bin/python -c 'import hypothesis; import django; import pydantic_djmodel; assert "/site-packages/" in pydantic_djmodel.__file__'
.venv/bin/python -m pytest -c pyproject.toml tests
.venv/bin/python -m pydantic_djmodel schema > "$WORK/schema.json"
