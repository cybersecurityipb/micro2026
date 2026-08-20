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
    TCP-LISTEN:31337,reuseaddr,fork,max-children=1 \
    EXEC:"/home/ctf/run.sh",pty,raw,echo=0,stderr
