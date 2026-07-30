FROM ubuntu:22.04

RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates socat util-linux \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd --system --gid 10001 oktagram \
    && useradd --system --uid 10001 --gid oktagram \
        --home-dir /home/oktagram --create-home \
        --shell /usr/sbin/nologin oktagram

WORKDIR /home/oktagram

COPY d8 snapshot_blob.bin icudtl.dat oktagram.js run.sh ./
COPY docker-entrypoint.sh /usr/local/bin/docker-entrypoint.sh

RUN chown -R root:root /home/oktagram \
    && chmod 0555 /home/oktagram /home/oktagram/d8 /home/oktagram/run.sh \
    && chmod 0444 /home/oktagram/snapshot_blob.bin \
        /home/oktagram/icudtl.dat /home/oktagram/oktagram.js \
    && chmod 0555 /usr/local/bin/docker-entrypoint.sh \
    && ln -s /tmp/.oktagram-flag /flag.txt

EXPOSE 1337

# The entrypoint must start as root so it can materialize GZCTF_FLAG as
# /flag.txt. It drops permanently to the unprivileged challenge user before
# running this command.
ENTRYPOINT ["/usr/local/bin/docker-entrypoint.sh"]
CMD ["socat", "-dd", "TCP-LISTEN:1337,reuseaddr,fork,max-children=16", "EXEC:timeout -s KILL 30 /home/oktagram/run.sh,stderr"]
