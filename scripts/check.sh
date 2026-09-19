#!/bin/sh
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
exec "$ROOT/scripts/conda-run.sh" /bin/sh "$ROOT/scripts/check-local.sh"
