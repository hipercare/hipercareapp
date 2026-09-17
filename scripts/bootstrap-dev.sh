#!/bin/sh
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
# Use the activated interpreter, without ambient PYTHONPATH or user-site injection.
exec python3 -I -B "$ROOT/scripts/developer-bootstrap.py" "$@"
