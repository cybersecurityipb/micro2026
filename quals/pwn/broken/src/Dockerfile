FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
    qemu-system-x86 \
    socat \
    cpio \
    gzip \
	fakeroot \
    && rm -rf /var/lib/apt/lists/*

RUN useradd -m ctf
WORKDIR /home/ctf

COPY bzImage /home/ctf/bzImage
COPY initramfs.cpio.gz /home/ctf/initramfs.cpio.gz
COPY run.sh /home/ctf/run.sh
COPY docker-entrypoint.sh /docker-entrypoint.sh

RUN chmod +x /home/ctf/run.sh /docker-entrypoint.sh && \
    chown -R root:ctf /home/ctf

USER ctf

EXPOSE 1337

CMD ["/docker-entrypoint.sh"]
