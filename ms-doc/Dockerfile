FROM ghcr.io/astral-sh/uv:python3.14-trixie-slim AS builder

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy

WORKDIR /apps/ms-doc

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*


RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=ms-doc/pyproject.toml,target=pyproject.toml \
    --mount=type=bind,source=ms-doc/uv.lock,target=uv.lock \
    --mount=type=bind,source=shared,target=/apps/shared \
    uv sync --frozen --no-dev --no-install-project

COPY shared /apps/shared
COPY ms-doc /apps/ms-doc

RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev

FROM python:3.14-slim-trixie

WORKDIR /apps/ms-doc

RUN apt-get update && apt-get install -y --no-install-recommends \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

COPY --from=builder /apps/shared /apps/shared
COPY --from=builder /apps/ms-doc /apps/ms-doc

ENV PATH="/apps/ms-doc/.venv/bin:$PATH" \
    QUEUE_NAME=${QUEUE_NAME}

RUN useradd -u 1000 chiphub \
    && chown -R chiphub:chiphub /apps/ms-doc
USER chiphub

CMD ["python", "-m", "ms_doc"]
