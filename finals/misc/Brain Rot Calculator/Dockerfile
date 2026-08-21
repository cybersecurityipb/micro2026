FROM ubuntu:22.04

RUN apt-get update && apt-get install -y --no-install-recommends \
    socat \
    python3 \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd --system --gid 10001 challenge \
    && useradd --system --uid 10001 --gid challenge --home-dir /home/ctfuser --shell /bin/sh ctfuser

WORKDIR /home/ctfuser
COPY calculator /home/ctfuser/calculator
COPY entrypoint.sh /home/ctfuser/entrypoint.sh

RUN chown -R root:root /home/ctfuser \
    && chmod 0555 /home/ctfuser /home/ctfuser/calculator /home/ctfuser/entrypoint.sh \
    && ln -sf /tmp/.brain-rot-flag /home/ctfuser/.flag_value

USER 10001:10001
EXPOSE 9999

ENTRYPOINT ["/home/ctfuser/entrypoint.sh"]
