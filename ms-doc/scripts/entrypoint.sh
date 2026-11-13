#!/usr/bin/env bash
set -euo pipefail

exec watchfiles --filter python "python -m ms_doc" /app/ms-doc/src /app/shared/src
