#!/usr/bin/env bash
set -euo pipefail

echo "[entrypoint] version=fix7-no-psycopg2" 

# Wait for DB TCP port to be reachable (no sync DB driver needed)
python - <<'PY'
import os, time, socket

host = os.getenv("DB_HOST", "db")
port = int(os.getenv("DB_PORT", "5432"))

deadline = time.time() + 60
last_err = None
while time.time() < deadline:
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(2)
    try:
        s.connect((host, port))
        s.close()
        print("DB port is reachable")
        break
    except Exception as e:
        last_err = e
        try:
            s.close()
        except Exception:
            pass
        time.sleep(1)
else:
    raise SystemExit(f"DB is not reachable after 60s: {last_err}")
PY

# Run migrations (async Alembic env.py)
alembic upgrade head

# Start API
exec uvicorn app.main:app --host 0.0.0.0 --port "${APP_PORT:-8000}"
