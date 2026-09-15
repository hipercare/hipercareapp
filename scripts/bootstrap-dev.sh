#!/bin/sh
set -eu

ROOT=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
cd "$ROOT"

for command in pnpm uv docker sugar; do
  if ! command -v "$command" >/dev/null 2>&1; then
    echo "Required command is unavailable: $command" >&2
    exit 1
  fi
done

if [ ! -f env/development.env ]; then
  cp env/development.env.example env/development.env
  echo "Created ignored env/development.env with synthetic local defaults."
fi

for variable in \
  RABBITMQ_DEFAULT_USER \
  RABBITMQ_DEFAULT_PASS \
  RABBITMQ_DEFAULT_VHOST \
  CELERY_BROKER_URL \
  HIPERCARE_PIPELINE_WORKER_IMAGE \
  HIPERCARE_AI_ENVIRONMENT \
  HIPERCARE_EHRFIRE_IMAGE \
  PIPELINE_DB_PASSWORD \
  EHRFIRE_DATABASE_URL \
  EHRFIRE_DJANGO_SECRET_KEY \
  PIPELINE_AI_BROKER_URL; do
  if ! grep -q "^${variable}=" env/development.env; then
    echo "env/development.env predates the worker stack and is missing ${variable}." >&2
    echo "Merge the worker/RabbitMQ values from env/development.env.example and retry." >&2
    exit 1
  fi
done

pnpm install
uv sync --all-packages --all-groups
sugar --profile development compose config >/dev/null

if [ "${1:-}" = "--start" ]; then
  sugar --profile development compose up \
    --services "edge,web,ehrfire-api,ehrfire-postgres,pipeline-api,celery-worker,pipeline-worker,postgres,rabbitmq,redis,object-storage,mailpit" \
    --options="--build -d"
  sugar --profile development compose exec \
    --services pipeline-api \
    --options="python manage.py migrate --noinput"
  sugar --profile development compose exec \
    --services ehrfire-api \
    --options="python manage.py migrate --noinput"
  echo "HiPerCare is available at http://localhost:3000"
else
  echo "Bootstrap complete. Run scripts/bootstrap-dev.sh --start to build and start the stack."
fi
