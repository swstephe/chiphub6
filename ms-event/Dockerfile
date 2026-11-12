# syntax=docker/dockerfile:1
FROM ghcr.io/astral-sh/uv:python3.14-trixie-slim AS builder
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy
WORKDIR /app/ms-event

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential libgomp1 \
    && rm -rf /var/lib/apt/lists/*


RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=ms-event/pyproject.toml,target=pyproject.toml \
    --mount=type=bind,source=ms-event/uv.lock,target=uv.lock \
    --mount=type=bind,source=shared,target=/app/shared \
    uv sync --frozen --no-dev --no-install-project

COPY shared /app/shared
COPY ms-event /app/ms-event

RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev

FROM python:3.14-slim-trixie

WORKDIR /app/ms-event

RUN apt-get update && apt-get install -y --no-install-recommends \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

COPY --from=builder /app/shared /app/shared
COPY --from=builder /app/ms-event /app/ms-event

ENV PATH="/app/ms-event/.venv/bin:$PATH" \
    PYTHONBUFFERED=1

COPY ms-event/scripts/entrypoint.sh /usr/local/bin/entrypoint.sh
RUN chmod +x /usr/local/bin/entrypoint.sh

RUN useradd -u 1000 chiphub \
    && chown -R chiphub:chiphub /app/ms-event /app/shared

USER chiphub

CMD ["/usr/local/bin/entrypoint.sh"]
