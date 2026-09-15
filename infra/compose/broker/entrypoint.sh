#!/bin/sh
# Separate worker broker identity/vhost. No public management listener.
set -eu
rm -f /tmp/hipercare-broker-ready
docker-entrypoint.sh rabbitmq-server &
server_pid=$!
trap 'kill -TERM "$server_pid" 2>/dev/null || true; wait "$server_pid" || true' INT TERM
ctl() { docker-entrypoint.sh rabbitmqctl "$@"; }
if ! (
  ctl await_startup &&
  ctl add_vhost "$PIPELINE_AI_BROKER_VHOST" &&
  (ctl add_user "$PIPELINE_AI_BROKER_USER" "$PIPELINE_AI_BROKER_PASSWORD" ||
    ctl change_password "$PIPELINE_AI_BROKER_USER" "$PIPELINE_AI_BROKER_PASSWORD") &&
  ctl set_permissions -p "$PIPELINE_AI_BROKER_VHOST" "$PIPELINE_AI_BROKER_USER" '.*' '.*' '.*'
) >/dev/null 2>&1; then
  echo 'Private broker initialization failed.' >&2
  kill -TERM "$server_pid"
  wait "$server_pid" || true
  exit 1
fi
touch /tmp/hipercare-broker-ready
wait "$server_pid"
