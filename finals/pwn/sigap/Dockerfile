FROM debian:stable-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends socat \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd --system --gid 10001 challenge \
    && useradd --system --uid 10001 --gid challenge --home-dir /home/ctf --shell /bin/sh challenge

WORKDIR /home/ctf

COPY sigap libc.so.6 ld-linux-x86-64.so.2 ./
COPY docker-entrypoint.sh /usr/local/bin/docker-entrypoint.sh

RUN chown -R root:root /home/ctf \
    && chmod 0555 /home/ctf /home/ctf/sigap /home/ctf/libc.so.6 /home/ctf/ld-linux-x86-64.so.2 \
    && ln -s /tmp/.sigap-flag /flag.txt \
    && ln -s /tmp/.sigap-flag /home/ctf/flag.txt \
    && chmod 0555 /usr/local/bin/docker-entrypoint.sh

USER 10001:10001
EXPOSE 1337

ENTRYPOINT ["/usr/local/bin/docker-entrypoint.sh"]
