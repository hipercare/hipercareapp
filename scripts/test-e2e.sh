#!/bin/sh
set -eu

: "${APP_BASE_URL:=http://localhost:3000}"
python3 - "$APP_BASE_URL" <<'PY'
import json
import sys
from urllib.request import urlopen

base_url = sys.argv[1].rstrip("/")
with urlopen(f"{base_url}/api/v1/health/", timeout=10) as response:
    payload = json.load(response)
if payload != {"service": "core-api", "status": "ok", "version": "v1"}:
    raise SystemExit(f"unexpected health response: {payload!r}")
print("same-origin core API smoke test passed")
PY
