FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

RUN apt-get update \
    && apt-get install -y --no-install-recommends socat \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd --system --gid 10001 challenge \
    && useradd --system --uid 10001 --gid challenge --home-dir /nonexistent --shell /usr/sbin/nologin challenge

WORKDIR /app
RUN pip install --no-cache-dir 'pycryptodome>=3.20,<4'

COPY chall.py ./
COPY docker-entrypoint.sh /usr/local/bin/docker-entrypoint.sh
COPY run.sh /app/run.sh

RUN chown -R root:root /app \
    && chmod -R 0555 /app \
    && chmod 0555 /usr/local/bin/docker-entrypoint.sh /app/run.sh

USER 10001:10001
EXPOSE 1337

ENTRYPOINT ["/usr/local/bin/docker-entrypoint.sh"]
