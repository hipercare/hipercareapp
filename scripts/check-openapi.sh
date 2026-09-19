#!/bin/sh
set -eu

ROOT=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
EXPECTED="$ROOT/packages/contracts/openapi/hipercare-core-v1.yaml"
GENERATED="$ROOT/packages/contracts/openapi/.hipercare-core-v1.generated.yaml"
trap 'rm -f "$GENERATED"' EXIT INT TERM

cd "$ROOT/services/pipeline/api"
python3 -E -s manage.py spectacular --file "$GENERATED" --format openapi --validate
if ! cmp -s "$EXPECTED" "$GENERATED"; then
  echo "Generated OpenAPI differs. Run scripts/export-openapi.sh and regenerate the client." >&2
  diff -u "$EXPECTED" "$GENERATED" || true
  exit 1
fi
