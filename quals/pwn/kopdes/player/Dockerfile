FROM ubuntu:22.04

RUN apt-get update && apt-get install -y --no-install-recommends socat \
    && rm -rf /var/lib/apt/lists/*

RUN useradd -m -s /bin/bash ctfuser

WORKDIR /home/ctfuser
COPY kopdes /home/ctfuser/kopdes
RUN chmod 755 /home/ctfuser/kopdes

ENV FLAG="ITFest26{REDACTED}"

USER ctfuser
EXPOSE 9999

ENTRYPOINT ["socat", "TCP-LISTEN:9999,reuseaddr,fork", "EXEC:/home/ctfuser/kopdes,stderr"]
