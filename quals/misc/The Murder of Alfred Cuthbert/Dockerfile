FROM python:3.13-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apt-get update \
    && apt-get install -y --no-install-recommends socat coreutils \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd --gid 10001 oracle \
    && useradd \
        --uid 10001 \
        --gid 10001 \
        --no-create-home \
        --home-dir /nonexistent \
        --shell /usr/sbin/nologin \
        oracle

WORKDIR /app

COPY main.py /app/main.py
COPY run.sh /app/run.sh

RUN chown -R root:root /app \
    && chmod 0444 /app/main.py \
    && chmod 0555 /app/run.sh

USER 10001:10001

EXPOSE 1337/tcp

ENTRYPOINT ["socat", "-T", "305", "TCP-LISTEN:1337,reuseaddr,fork,nodelay,max-children=16", "EXEC:/app/run.sh,stderr"]
