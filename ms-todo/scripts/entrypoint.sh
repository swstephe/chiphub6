#!/usr/bin/env bash
set -euo pipefail

exec watchfiles --filter python \
  "python -m ms_todo.manage rqworker todo" \
   /app/ms-todo \
   /app/shared
