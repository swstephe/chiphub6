#!/usr/bin/env bash
set -euo pipefail

exec watchfiles --filter python \
  "python -m ms_message.manage rqworker message" \
   /app/ms-message \
   /app/shared/src
