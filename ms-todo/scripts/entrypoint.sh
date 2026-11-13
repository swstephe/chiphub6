#!/usr/bin/env bash
set -euo pipefail

exec watchfiles --filter python "python -m ms_todo" /app/ms-todo/src /app/shared/src
