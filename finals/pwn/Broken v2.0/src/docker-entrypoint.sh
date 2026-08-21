#!/bin/sh
set -eu

if [ -z "${GZCTF_FLAG:-}" ]; then
    echo "error: GZCTF_FLAG is empty or was not injected" >&2
    exit 1
fi

umask 077
printf '%s' "$GZCTF_FLAG" > /tmp/.broken-flag
unset GZCTF_FLAG

exec socat \
    -T 180 \
    TCP-LISTEN:1337,reuseaddr,fork,nodelay,max-children=4 \
    EXEC:"/home/ctf/run.sh",stderr
