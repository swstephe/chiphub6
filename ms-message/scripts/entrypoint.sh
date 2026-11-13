#!/usr/bin/env bash
set -euo pipefail

exec watchfiles --filter python "python -m ms_message" /app/ms-message/src /app/shared/src
