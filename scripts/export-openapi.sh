#!/bin/sh
set -eu
cd "$(dirname "$0")/../services/core-api"
uv run python manage.py spectacular \
  --file ../../packages/contracts/openapi/hipercare-core-v1.yaml \
  --format openapi \
  --validate
