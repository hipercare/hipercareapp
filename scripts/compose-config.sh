#!/bin/sh
set -eu

ROOT=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
cd "$ROOT"

for environment in development test ci; do
  docker compose \
    --env-file "env/$environment.env.example" \
    -f infra/compose/base.yaml \
    -f "infra/compose/$environment.yaml" \
    config --quiet
done

for environment in staging production; do
  env \
    EHRFIRE_DJANGO_SECRET_KEY=config-validation-only \
    EHRFIRE_ADMIN_PASSWORD=config-validation-only \
    EHRFIRE_DB_PASSWORD=config-validation-only \
    EHRFIRE_DATABASE_URL=postgresql://ehrfire_app:config-validation-only@ehrfire-postgres:5432/ehrfire_config \
    PIPELINE_DB_PASSWORD=config-validation-only \
    PIPELINE_AI_BROKER_PASSWORD=config-validation-only \
    PIPELINE_AI_BROKER_URL=amqp://hipercare_pipeline_ai:config-validation-only@rabbitmq:5672/pipeline-ai \
    DJANGO_SECRET_KEY=config-validation-only \
    POSTGRES_PASSWORD=config-validation-only \
    N8N_DB_PASSWORD=config-validation-only \
    IDENTITY_DB_PASSWORD=config-validation-only \
    REDIS_PASSWORD=config-validation-only \
    OBJECT_STORAGE_ROOT_USER=config-validation-only \
    OBJECT_STORAGE_ROOT_PASSWORD=config-validation-only \
    N8N_ENCRYPTION_KEY=config-validation-only-at-least-32-characters \
    RABBITMQ_DEFAULT_PASS=config-validation-only \
    CELERY_BROKER_URL=amqp://hipercare_celery:config-validation-only@rabbitmq:5672/hipercare \
    docker compose \
      --env-file "env/$environment.env.example" \
      -f infra/compose/base.yaml \
      -f "infra/compose/$environment.yaml" \
      config --quiet
done
