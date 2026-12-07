#!/bin/sh
# Separate worker broker identity/vhost. No public management listener.
set -eu
rm -f /tmp/hipercare-broker-ready
docker-entrypoint.sh rabbitmq-server &
server_pid=$!
stop_server() {
  kill -TERM "$server_pid" 2>/dev/null || true
  wait "$server_pid" || true
}
trap 'stop_server; exit 0' INT TERM
fail() {
  printf 'Private broker initialization failed during %s.\n' "$1" >&2
  stop_server
  exit 1
}
ctl() { su-exec rabbitmq rabbitmqctl "$@"; }

# Let the server create its own cookie before a CLI can try to create one.
cookie="${RABBITMQ_DATA_DIR:-/var/lib/rabbitmq}/.erlang.cookie"
attempt=0
until [ -s "$cookie" ]; do
  kill -0 "$server_pid" 2>/dev/null || fail "server startup"
  [ "$attempt" -lt 60 ] || fail "cookie initialization"
  attempt=$((attempt + 1))
  sleep 1
done

ctl await_startup >/dev/null 2>&1 || fail "server readiness"
ctl add_vhost "$PIPELINE_AI_BROKER_VHOST" >/dev/null 2>&1 || fail "worker virtual host setup"
(ctl add_user "$PIPELINE_AI_BROKER_USER" "$PIPELINE_AI_BROKER_PASSWORD" ||
  ctl change_password "$PIPELINE_AI_BROKER_USER" "$PIPELINE_AI_BROKER_PASSWORD") \
  >/dev/null 2>&1 || fail "worker user setup"
ctl set_permissions -p "$PIPELINE_AI_BROKER_VHOST" "$PIPELINE_AI_BROKER_USER" '.*' '.*' '.*' \
  >/dev/null 2>&1 || fail "worker permission setup"
touch /tmp/hipercare-broker-ready
wait "$server_pid"
