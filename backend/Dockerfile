# syntax=docker/dockerfile:1
FROM ghcr.io/astral-sh/uv:python3.14-trixie-slim AS builder
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy
WORKDIR /app/backend

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
    build-essential libpq-dev libpq5 curl \
    && rm -rf /var/lib/apt/lists/*

RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=backend/pyproject.toml,target=pyproject.toml \
    --mount=type=bind,source=backend/uv.lock,target=uv.lock \
    --mount=type=bind,source=shared,target=/app/shared \
    uv sync --frozen --no-dev --no-install-project

COPY shared /app/shared
COPY backend /app/backend

RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev

FROM python:3.14-slim-trixie

WORKDIR /app/backend

RUN apt-get update \
    && apt-get install -y --no-install-recommends libpq5 curl \
    && rm -rf /usr/lib/apt/lists/*

COPY --from=builder /app/shared /app/shared
COPY --from=builder /app/backend /app/backend

ENV PATH="/app/backend/.venv/bin:$PATH" \
    PYTHONBUFFERED=1

COPY backend/scripts/entrypoint.sh /usr/local/bin/entrypoint.sh
RUN chmod +x /usr/local/bin/entrypoint.sh

RUN useradd -u 1000 chiphub \
    && chown -R chiphub:chiphub /app/backend /app/shared

USER chiphub

EXPOSE 8000

CMD ["/usr/local/bin/entrypoint.sh"]
