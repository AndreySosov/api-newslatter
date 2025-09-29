FROM harbor.alikson-tech.ru/library/python:3.12-slim-bookworm

RUN apt update ; apt upgrade -y
RUN apt install -y gcc build-essential pkg-config libzstd-dev netcat-openbsd 
RUN apt autoremove -y ; apt clean ; apt autoclean
RUN rm -rf /var/lib/apt/lists/*

COPY docker/supervisor/supervisor.conf /etc/supervisor/conf.d/supervisor.conf

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/usr/src/app

RUN pip install uv

COPY pyproject.toml .
COPY alembic.ini .

RUN uv pip install --system -r pyproject.toml

RUN useradd --create-home -s /bin/bash app
RUN chown -R app:app /app
#RUN chmod -R 770 /app
RUN chmod -R 777 /root

COPY --chown=app:app src ./src
COPY --chown=app:app tests ./tests
COPY --chown=app:app env.txt ./.env
COPY --chown=app:app docker ./docker

CMD ["/usr/bin/supervisord"]

HEALTHCHECK --start-period=10s --interval=20s --timeout=20s --retries=3 CMD curl -f http://127.0.0.1:8000/health/ || exit 1

EXPOSE 8000