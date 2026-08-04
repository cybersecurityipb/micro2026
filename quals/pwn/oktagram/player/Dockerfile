FROM ubuntu:22.04

RUN apt-get update && apt-get install -y ca-certificates socat --no-install-recommends \
    && rm -rf /var/lib/apt/lists/* \
    && useradd -m oktagram

WORKDIR /home/oktagram
COPY d8 snapshot_blob.bin icudtl.dat oktagram.js run.sh ./
COPY flag.txt.example /flag.txt

RUN chmod 0555 /home/oktagram ./d8 ./run.sh \
    && chmod 0444 ./snapshot_blob.bin ./icudtl.dat ./oktagram.js \
    && chmod 0444 /flag.txt && chown root:root /flag.txt

USER oktagram
EXPOSE 1337

CMD ["socat", "-dd", "TCP-LISTEN:1337,reuseaddr,fork", "EXEC:timeout -s KILL 30 bash ./run.sh,stderr"]
