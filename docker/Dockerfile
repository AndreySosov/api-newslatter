#------------------------------------------------------
# Глобальные переменные
#------------------------------------------------------

ARG IMAGE_NAME

#------------------------------------------------------
# Формируем базовый образ с исходниками и библиотеками
#------------------------------------------------------

FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim AS build-image-base

WORKDIR /app

ENV UV_COMPILE_BYTECODE=1
ENV UV_LINK_MODE=copy
ENV UV_PYTHON_DOWNLOADS=0
ENV PATH="/app/.venv/bin:$PATH"
ENV PYTHONPATH="/app"
ENV TZ "Europe/Moscow"

COPY ./pyproject.toml /app/pyproject.toml

RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    uv sync --locked --no-install-project

COPY env.txt ./.env
COPY ./src/ /app/src
COPY ./alembic.ini /app/alembic.ini
COPY ./justfile /app/justfile
COPY ./tests /app/tests

RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    uv sync --locked

#------------------------------------------------------
# Запускаем линтер из базового образа
#------------------------------------------------------

FROM ${IMAGE_NAME}:build-image-base AS linter

RUN just lint

#------------------------------------------------------
# Запуск mypy из базового образа
#------------------------------------------------------

FROM ${IMAGE_NAME}:build-image-base AS mypy

RUN just mypy

#------------------------------------------------------
# Запуск tests из базового образа
#------------------------------------------------------

FROM ${IMAGE_NAME}:build-image-base AS tests

RUN just test ci_cd

#------------------------------------------------------
# Завершаем перенос готового кода в конечный образ
#------------------------------------------------------

FROM harbor.alikson-tech.ru/library/python:3.12-slim-bookworm AS build-image-final

RUN apt update ; apt upgrade -y
RUN apt install -y gcc make file libwww-perl libc6-dev build-essential libzstd-dev libffi-dev zlib1g-dev
RUN apt autoremove -y ; apt clean ; apt autoclean
RUN rm -rf /var/lib/apt/lists/*

COPY docker/supervisor/supervisor.conf /etc/supervisor/conf.d/supervisor.conf

WORKDIR /app

RUN useradd --create-home -s /bin/bash app
RUN chown -R app:app /app
#RUN chmod -R 770 /app
RUN chmod -R 777 /root

COPY --from=build-image-base --chown=app:app /app /app
COPY --chown=app:app env.txt /app/.env
COPY --chown=app:app docker docker

ENV TZ "Europe/Moscow"
ENV PATH="/app/.venv/bin:$PATH"
ARG HOME="/app"
ENV PYTHONPATH="/app"

HEALTHCHECK --start-period=10s --interval=20s --timeout=20s --retries=3 CMD curl -f http://127.0.0.1:8000/health || exit 1

CMD ["/usr/bin/supervisord"]

EXPOSE 8000

#-------------------------------------------------------

