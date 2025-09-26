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

RUN uv pip install --system -r pyproject.toml

COPY src ./src
COPY tests ./tests
COPY env.txt ./.env
COPY docker ./docker

RUN useradd --create-home -s /bin/bash app
RUN chown -R app:app /app
#RUN chmod -R 770 /app
RUN chmod -R 777 /root

CMD ["/usr/bin/supervisord"]
