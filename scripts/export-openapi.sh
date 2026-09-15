#!/bin/sh
set -eu
cd "$(dirname "$0")/../services/pipeline/api"
uv run python manage.py spectacular \
  --file ../../../packages/contracts/openapi/hipercare-core-v1.yaml \
  --format openapi \
  --validate
