FROM debian:stable-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
        socat \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd --system --gid 10001 challenge \
    && useradd --system --uid 10001 --gid challenge --home-dir /nonexistent --shell /usr/sbin/nologin challenge

WORKDIR /opt/ojs_ipb

COPY libc.so.6 ld-linux-x86-64.so.2 ojs_ipb ./
COPY docker-entrypoint.sh /usr/local/bin/docker-entrypoint.sh

RUN chown -R root:root /opt/ojs_ipb \
    && chmod 0555 /opt/ojs_ipb /opt/ojs_ipb/ojs_ipb /opt/ojs_ipb/libc.so.6 /opt/ojs_ipb/ld-linux-x86-64.so.2 \
    && ln -s /tmp/.ojs-ipb-flag /flag.txt \
    && ln -s /tmp/.ojs-ipb-flag /opt/ojs_ipb/flag.txt \
    && chmod 0555 /usr/local/bin/docker-entrypoint.sh

USER 10001:10001
EXPOSE 1337

ENTRYPOINT ["/usr/local/bin/docker-entrypoint.sh"]
