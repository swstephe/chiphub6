#!/usr/bin/env bash
set -euo pipefail

exec watchfiles --filter python \
  "python -m ms_event.manage rqworker event" \
   /app/ms-event \
   /app/shared
