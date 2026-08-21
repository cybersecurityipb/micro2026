FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
    qemu-system-x86 \
    socat \
    cpio \
    gzip \
    && rm -rf /var/lib/apt/lists/*

RUN groupadd --system --gid 10001 challenge \
    && useradd --system --uid 10001 --gid challenge --home-dir /home/ctf --shell /bin/sh challenge
WORKDIR /home/ctf

COPY bzImage /home/ctf/bzImage
COPY initramfs.cpio.gz /home/ctf/initramfs.cpio.gz
COPY run.sh /home/ctf/run.sh
COPY docker-entrypoint.sh /docker-entrypoint.sh

RUN chmod 0555 /home/ctf/run.sh /docker-entrypoint.sh && \
    chown -R root:challenge /home/ctf

USER 10001:10001

EXPOSE 1337
CMD ["/docker-entrypoint.sh"]
