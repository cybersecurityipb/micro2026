#!/bin/sh
set -eu

if [ -z "${GZCTF_FLAG:-}" ]; then
  echo "error: GZCTF_FLAG is empty or was not injected" >&2
  exit 1
fi

if [ "${#GZCTF_FLAG}" -gt 127 ]; then
  echo "error: GZCTF_FLAG exceeds 127 characters" >&2
  exit 1
fi

FLAG_FILE="${FLAG_FILE:-/tmp/.reak-flag}"
umask 077
printf '%s' "$GZCTF_FLAG" > "$FLAG_FILE"
chmod 0400 "$FLAG_FILE"
export FLAG_FILE
unset GZCTF_FLAG
unset FLAG

export ADMIN_TOKEN="${ADMIN_TOKEN:-hb_$(head -c16 /dev/urandom | od -An -tx1 | tr -d ' \n')}"
exec node server.js
