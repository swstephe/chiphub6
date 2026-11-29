# syntax=docker/dockerfile:1
FROM ghcr.io/astral-sh/uv:python3.14-trixie-slim AS builder
ARG SERVICE
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PROJECT_ENVIRONMENT=/opt/venv
WORKDIR /app/ms-${SERVICE}

RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=ms-${SERVICE}/pyproject.toml,target=pyproject.toml \
    --mount=type=bind,source=ms-${SERVICE}/uv.lock,target=uv.lock \
    --mount=type=bind,source=shared,target=/app/shared \
    uv sync --frozen --no-dev --no-install-project

COPY shared /app/shared
COPY ms-${SERVICE} .

RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev

FROM python:3.14-slim-trixie
ARG SERVICE
ENV SERVICE=${SERVICE} \
    DJANGO_SETTINGS_MODULE=shared.settings \
    PATH="/opt/venv/bin:$PATH" \
    PYTHONUNBUFFERED=1
WORKDIR /app/ms-${SERVICE}

RUN apt-get update && apt-get install -y --no-install-recommends \
        libgomp1 \
    && rm -rf /var/lib/apt/lists/*

COPY --from=builder /opt/venv /opt/venv
COPY --from=builder /app /app

CMD exec watchfiles --filter python "python -m django rqworker ${SERVICE}" "/app/ms-${SERVICE}" /app/shared
