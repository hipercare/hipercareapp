#!/bin/sh
set -eu

ROOT=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
cd "$ROOT"
mkdir -p .local-data
BACKUP=.local-data/synthetic-restore-drill.dump
COMPOSE="docker compose --env-file env/ci.env.example -f infra/compose/base.yaml -f infra/compose/ci.yaml"

cleanup() {
  $COMPOSE down -v || true
  rm -f "$BACKUP"
}
trap cleanup EXIT INT TERM

$COMPOSE up -d --wait postgres
$COMPOSE exec -T postgres psql -U hipercare -d hipercare_ci -v ON_ERROR_STOP=1 \
  -c "CREATE TABLE restore_probe (value text NOT NULL); INSERT INTO restore_probe VALUES ('synthetic-only');"
$COMPOSE exec -T postgres pg_dump -U hipercare -d hipercare_ci --format=custom >"$BACKUP"
$COMPOSE exec -T postgres createdb -U hipercare hipercare_restore_drill
$COMPOSE exec -T postgres pg_restore -U hipercare -d hipercare_restore_drill --exit-on-error <"$BACKUP"
VALUE=$($COMPOSE exec -T postgres psql -U hipercare -d hipercare_restore_drill -Atc "SELECT value FROM restore_probe")
test "$VALUE" = "synthetic-only"
echo "Synthetic PostgreSQL backup restore drill passed."
