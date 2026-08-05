#!/bin/sh

set -eu

FLAG_PATH="/tmp/.prime-era-flag"

if [ -z "${GZCTF_FLAG:-}" ]; then
    echo "error: GZCTF_FLAG is required" >&2
    exit 1
fi

if [ "${#GZCTF_FLAG}" -gt 127 ]; then
    echo "error: GZCTF_FLAG exceeds 127 characters" >&2
    exit 1
fi

umask 077
printf '%s' "$GZCTF_FLAG" > "$FLAG_PATH"
chmod 0400 "$FLAG_PATH"
unset GZCTF_FLAG

exec socat \
    -T 305 \
    TCP-LISTEN:1337,reuseaddr,fork,nodelay,max-children=4 \
    EXEC:/app/run.sh,stderr
