#!/usr/bin/env bash
set -euo pipefail

export DJANGO_SETTINGS_MODULE=shared.settings

exec watchfiles --filter python \
  "python -m django rqworker contact" \
  /app/ms-contact \
  /app/shared
