#!/usr/bin/env bash
set -euo pipefail

api_base_url="${UGS_API_BASE_URL:-http://127.0.0.1:18080}"

backend_uid="$(docker compose exec -T backend id -u)"
if [[ ! "$backend_uid" =~ ^[0-9]+$ ]] || [[ "$backend_uid" == "0" ]]; then
  echo "FAIL: backend container must run as a non-root UID; actual UID: $backend_uid" >&2
  exit 1
fi
echo "PASS: backend container runs as UID $backend_uid (non-root)."

backend_binding="$(docker compose port backend 8000)"
if [[ "$backend_binding" != 127.0.0.1:* ]]; then
  echo "FAIL: backend port is not loopback-only: $backend_binding" >&2
  exit 1
fi
echo "PASS: backend host binding is $backend_binding."

database_binding="$(docker compose port db 5432)"
if [[ "$database_binding" != 127.0.0.1:* ]]; then
  echo "FAIL: PostgreSQL host port is not loopback-only: $database_binding" >&2
  exit 1
fi
echo "PASS: PostgreSQL host binding is $database_binding."

deadline=$((SECONDS + 90))
health_status=""
ready_status=""
while (( SECONDS < deadline )); do
  health_status="$(curl --silent --output /tmp/ugs-health.json --write-out '%{http_code}' "$api_base_url/health" || true)"
  ready_status="$(curl --silent --output /tmp/ugs-ready.json --write-out '%{http_code}' "$api_base_url/ready" || true)"
  if [[ "$health_status" == "200" && "$ready_status" == "200" ]]; then
    break
  fi
  sleep 2
done

if [[ "$health_status" != "200" || "$ready_status" != "200" ]]; then
  echo "FAIL: health HTTP $health_status; readiness HTTP $ready_status" >&2
  docker compose ps --all
  docker compose logs --no-color backend db || true
  exit 1
fi

python - <<'PY'
import json
from pathlib import Path

health = json.loads(Path("/tmp/ugs-health.json").read_text(encoding="utf-8"))
ready = json.loads(Path("/tmp/ugs-ready.json").read_text(encoding="utf-8"))
assert health == {"status": "ok"}, health
assert ready == {"status": "ready", "dependencies": {"database": "ok"}}, ready
print(f"PASS: GET /health -> {health}")
print(f"PASS: GET /ready -> {ready}")
PY
