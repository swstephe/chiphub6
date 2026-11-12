#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MONOREPO_ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"
THIS_IMAGE="${THIS_IMAGE:-chiphub6-ms-event:latest}"

DOCKER_BUILDKIT=1 docker build \
  --ssh default \
  -f "${MONOREPO_ROOT}/ms-event/Dockerfile" \
  -t "${THIS_IMAGE}" \
  "${MONOREPO_ROOT}"

echo "Build ${THIS_IMAGE}"
