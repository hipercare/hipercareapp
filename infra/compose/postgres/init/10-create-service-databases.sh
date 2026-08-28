#!/bin/sh
set -eu

psql --set=ON_ERROR_STOP=1 \
  --username "$POSTGRES_USER" \
  --dbname "$POSTGRES_DB" \
  --set=n8n_user="$N8N_DB_USER" \
  --set=n8n_password="$N8N_DB_PASSWORD" \
  --set=n8n_database="$N8N_DB_NAME" \
  --set=identity_user="$IDENTITY_DB_USER" \
  --set=identity_password="$IDENTITY_DB_PASSWORD" \
  --set=identity_database="$IDENTITY_DB_NAME" <<'SQL'
SELECT format('CREATE ROLE %I LOGIN PASSWORD %L', :'n8n_user', :'n8n_password')
WHERE NOT EXISTS (SELECT FROM pg_roles WHERE rolname = :'n8n_user') \gexec
SELECT format('CREATE DATABASE %I OWNER %I', :'n8n_database', :'n8n_user')
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = :'n8n_database') \gexec

SELECT format('CREATE ROLE %I LOGIN PASSWORD %L', :'identity_user', :'identity_password')
WHERE NOT EXISTS (SELECT FROM pg_roles WHERE rolname = :'identity_user') \gexec
SELECT format('CREATE DATABASE %I OWNER %I', :'identity_database', :'identity_user')
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = :'identity_database') \gexec
SQL
