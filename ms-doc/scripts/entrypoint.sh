#!/usr/bin/env bash
set -euo pipefail

exec watchfiles --filter python \
  "python -m ms_doc.manage rqworker doc" \
   /app/ms-doc \
   /app/shared
