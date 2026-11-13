#!/usr/bin/env bash
set -euo pipefail

exec watchfiles --filter python "python -m ms_contact" /app/ms-contact/src /app/shared/src
