#!/usr/bin/env bash
set -euo pipefail

python manage.py migrate --noinput
python manage.py shell -c "from shared.adapters.store.seaweed import ensure_bucket; ensure_bucket()"
python manage.py collectstatic --noinput

exec uvicorn backend.asgi:application \
    --host 0.0.0.0 \
    --port 8000 \
    --reload \
    --reload-dir /app/backend \
    --reload-dir /app/shared
