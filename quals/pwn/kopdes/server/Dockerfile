FROM ubuntu:22.04

RUN apt-get update && apt-get install -y --no-install-recommends socat \
    && rm -rf /var/lib/apt/lists/*

RUN groupadd --system --gid 10001 ctfuser \
    && useradd --system --uid 10001 --gid ctfuser \
        --home-dir /home/ctfuser --create-home \
        --shell /usr/sbin/nologin ctfuser

WORKDIR /home/ctfuser
COPY kopdes /opt/kopdes/kopdes
COPY entrypoint.sh /usr/local/bin/kopdes-entrypoint
COPY run.sh /usr/local/bin/kopdes-run

RUN chown -R root:root /opt/kopdes /usr/local/bin/kopdes-entrypoint \
        /usr/local/bin/kopdes-run \
    && chmod 0555 /opt/kopdes/kopdes /usr/local/bin/kopdes-entrypoint \
        /usr/local/bin/kopdes-run

USER ctfuser

ENTRYPOINT ["/usr/local/bin/kopdes-entrypoint"]
