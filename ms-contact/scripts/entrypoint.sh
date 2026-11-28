#!/usr/bin/env bash
set -euo pipefail

exec watchfiles --filter python \
  "python -m ms_contact.manage rqworker contact" \
  /app/ms-contact \
  /app/shared
