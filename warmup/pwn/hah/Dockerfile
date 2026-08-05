FROM ubuntu:24.04

RUN apt-get update && \
    apt-get install -y --no-install-recommends socat && \
    rm -rf /var/lib/apt/lists/*

RUN useradd -m -d /home/ctf -s /usr/sbin/nologin ctf

WORKDIR /home/ctf
COPY vuln /home/ctf/vuln
COPY entrypoint.sh /entrypoint.sh

RUN chmod +x /entrypoint.sh && \
    chmod 755 /home/ctf/vuln && \
    chown -R root:root /home/ctf/vuln

EXPOSE 9999

ENTRYPOINT ["/entrypoint.sh"]
