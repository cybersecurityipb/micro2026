FROM python:3.12-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apt-get update \
    && apt-get install -y --no-install-recommends socat \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd --gid 10001 challenge \
    && useradd \
        --uid 10001 \
        --gid 10001 \
        --no-create-home \
        --home-dir /nonexistent \
        --shell /usr/sbin/nologin \
        challenge

WORKDIR /app

COPY chall.py /app/chall.py
COPY run.sh /app/run.sh
COPY docker-entrypoint.sh /usr/local/bin/docker-entrypoint.sh

RUN chown -R root:root /app /usr/local/bin/docker-entrypoint.sh \
    && chmod 0444 /app/chall.py \
    && chmod 0555 /app/run.sh /usr/local/bin/docker-entrypoint.sh

USER 10001:10001

EXPOSE 1337/tcp

ENTRYPOINT ["/usr/local/bin/docker-entrypoint.sh"]
