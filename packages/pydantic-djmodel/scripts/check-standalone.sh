#!/bin/sh
# No Docker, retained database, external service, or private workspace dependency.
set -eu
PACKAGE=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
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
uv sync --group test
uv build --no-sources --out-dir "$WORK/dist"
# Replace the editable install with the independently built wheel.
uv pip uninstall --python .venv/bin/python pydantic-djmodel
uv pip install --python .venv/bin/python --no-deps "$WORK"/dist/*.whl
.venv/bin/python -c 'import hypothesis; import django; import pydantic_djmodel; assert "/site-packages/" in pydantic_djmodel.__file__'
.venv/bin/python -m pytest -c pyproject.toml tests
.venv/bin/python -m pydantic_djmodel schema > "$WORK/schema.json"
