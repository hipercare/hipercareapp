#!/bin/sh
set -eu

ROOT=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
cd "$ROOT"
ENV_FILE=env/test.env.example

compose() {
  docker compose --env-file "$ENV_FILE" -f infra/compose/base.yaml -f infra/compose/test.yaml "$@"
}

failure_diagnostics() {
  echo "Integration test failed; collecting synthetic test service diagnostics..." >&2
  compose ps --all >&2 || true
  compose logs --no-color --tail=200 celery-worker rabbitmq >&2 || true
  compose exec -T rabbitmq rabbitmqctl -q list_queues \
    -p hipercare name type consumers messages_ready messages_unacknowledged >&2 || true
}

cleanup() {
  status=$?
  trap - EXIT INT TERM
  if [ "$status" -ne 0 ]; then
    failure_diagnostics
  fi
  compose down -v || true
  exit "$status"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

compose \
  up -d --build postgres rabbitmq redis object-storage object-storage-init
compose \
  run --rm --build core-api python manage.py migrate --noinput
compose \
  run --rm core-api python manage.py check
compose \
  up -d --wait --wait-timeout 90 celery-worker
compose \
  run --rm core-api python manage.py smoke_celery_document_job --timeout 60
