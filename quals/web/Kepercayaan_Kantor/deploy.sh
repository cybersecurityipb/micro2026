#!/usr/bin/env bash
# Local/VPS docker-compose helper. For GZCTF use the root Dockerfile directly.
set -euo pipefail
cd "$(dirname "$0")"

if ! command -v docker >/dev/null 2>&1; then
  echo "[!] Docker belum terpasang. Install Docker terlebih dahulu." >&2
  exit 1
fi

if docker compose version >/dev/null 2>&1; then
  DC=(docker compose)
elif command -v docker-compose >/dev/null 2>&1; then
  DC=(docker-compose)
else
  echo "[!] docker compose tidak ditemukan." >&2
  exit 1
fi

if [[ ! -f .env ]]; then
  cp .env.example .env
  if command -v openssl >/dev/null 2>&1; then
    TOKEN="$(openssl rand -hex 32)"
    sed -i "s/^ADMIN_TOKEN=.*/ADMIN_TOKEN=${TOKEN}/" .env
  fi
  echo "[*] .env dibuat untuk LOCAL TEST. Flag kompetisi GZCTF tetap berasal dari GZCTF_FLAG runtime."
fi

"${DC[@]}" up -d --build
"${DC[@]}" ps

echo "[+] Local challenge: http://127.0.0.1:${WEB_PORT:-8080}/"
