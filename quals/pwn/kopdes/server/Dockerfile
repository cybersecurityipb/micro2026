# Dockerfile — Kopdes Makmur Jaya (pwn) untuk platform GZCTF.
#
# Base ubuntu:22.04. Install socat, salin binary + entrypoint, expose port,
# jalan sebagai user non-root. ENTRYPOINT: entrypoint.sh -> socat fork.
#
# Build & run (server):
#   docker build -t kopdes .
#   docker run -d -p 9999:9999 -e GZCTF_FLAG='flag{...}' kopdes
#
# Keamanan flag:
#   - entrypoint.sh MEMISAHKAN flag dari environment: flag ditulis ke file
#     private /home/ctfuser/.flag_value (chmod 600), lalu GZCTF_FLAG/FLAG
#     di-unset SEBELUM socat start. Jadi TIDAK ada proses (socat/child) yang
#     menyimpan flag di /proc/<pid>/environ.
#   - Binary membaca file tsb, menyimpan di buffer internal, lalu file
#     di-unlink. Tidak ada jejak flag di memori/disk/env setelah itu.
#
# Build context: jalankan dari root project. Binary disalin dari hasil
# `make build` (dibangun di host) — image tidak butuh gcc.

FROM ubuntu:22.04

# Hanya butuh socat di runtime.
RUN apt-get update && apt-get install -y --no-install-recommends socat \
    && rm -rf /var/lib/apt/lists/*

# User non-root yang menjalankan service.
RUN useradd -m -s /bin/bash ctfuser

WORKDIR /home/ctfuser
COPY kopdes /home/ctfuser/kopdes
COPY entrypoint.sh /home/ctfuser/entrypoint.sh
RUN chmod 755 /home/ctfuser/kopdes /home/ctfuser/entrypoint.sh

# placeholder env (hanya agar container bisa boot di dev). Saat start,
# entrypoint memindahkan GZCTF_FLAG/FLAG ke file private & unset dari env.
ENV GZCTF_FLAG="flag{set_me_via_env}"

USER ctfuser
EXPOSE 9999

ENTRYPOINT ["/home/ctfuser/entrypoint.sh"]
