#!/bin/sh
set -eu
cd "$(dirname "$0")/../services/pipeline/api"
python3 -E -s manage.py spectacular \
  --file ../../../packages/contracts/openapi/hipercare-core-v1.yaml \
  --format openapi \
  --validate
