#!/bin/sh
# Public-intended browser client only; no product frontend or publication.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
cd "$ROOT"
python3 - <<'PY_ENV'
import os
if any(os.getenv(key) for key in (
    "NPM_CONFIG_REGISTRY", "npm_config_registry", "NPM_CONFIG_USERCONFIG",
    "npm_config_userconfig", "NPM_TOKEN", "NODE_AUTH_TOKEN",
    "EHRFIRE_DATABASE_URL", "HIPERCARE_DATABASE_URL", "DJANGO_SECRET_KEY",
)):
    raise SystemExit("Refusing inherited service or package-index/configuration overrides")
PY_ENV
TEMP=$(python3 - "$ROOT" <<'PY_COPY'
import sys
from pathlib import Path
root = Path(sys.argv[1])
sys.path.insert(0, str(root / "packages/operations-kit/src"))
from operations_kit.extraction import materialize, verify
path, _ = materialize(root, "browser-client")
verify(root, path)
print(path)
PY_COPY
)
# Only the newly created owned rehearsal is removed.
trap 'rm -rf "$TEMP"' EXIT INT TERM
cd "$TEMP/packages/ehrfire-client"
export NPM_CONFIG_USERCONFIG=/dev/null NPM_CONFIG_GLOBALCONFIG=/dev/null
pnpm install --registry=https://registry.npmjs.org
pnpm typecheck
pnpm test
pnpm build
# No pack, registry upload, Git initialization, tag, push or mirror.
