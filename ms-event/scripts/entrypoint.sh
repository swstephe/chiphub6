#!/usr/bin/env bash
set -euo pipefail

exec watchfiles --filter python "python -m ms_event" /app/ms-event/src /app/shared/src
