FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim AS builder

WORKDIR /app

ENV UV_COMPILE_BYTECODE=1
ENV UV_LINK_MODE=copy
ENV UV_PYTHON_DOWNLOADS=0
ENV PATH="/app/.venv/bin:$PATH"
ENV PYTHONPATH="/app"
ENV TZ "Europe/Moscow"

COPY pyproject.toml /app/pyproject.toml

RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --locked --no-install-project

COPY ./src/ /app/src
COPY ./tests/ /app/tests
COPY ./alembic.ini /app

RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --locked


FROM python:3.12-slim

ARG USER_ID="10001"
ARG GROUP_ID="app"
ARG HOME="/app"
ENV PYTHONPATH="/app"
ENV TZ "Europe/Moscow"

RUN groupadd --gid ${USER_ID} ${GROUP_ID} && \
    useradd --create-home --uid ${USER_ID} --gid ${GROUP_ID} --home-dir /app ${GROUP_ID}

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    file \
    gcc \
    libwww-perl \
    libc6-dev \
    build-essential \
    libzstd-dev \
    net-tools \
    vim \
    curl \
    iputils-ping \
    netcat-openbsd \
    && apt-get autoremove -y && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

WORKDIR ${HOME}

COPY --from=builder --chown=app:app /app /app

ENV PATH="/app/.venv/bin:$PATH"

RUN chown -R ${USER_ID}:${GROUP_ID} ${HOME}
USER ${USER_ID}
