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

umask 077
printf '%s' "$GZCTF_FLAG" > /tmp/.sigap-flag
chmod 0400 /tmp/.sigap-flag
unset GZCTF_FLAG
unset FLAG

exec socat -T 180 TCP-LISTEN:1337,reuseaddr,fork,nodelay,max-children=64 \
    EXEC:"/home/ctf/ld-linux-x86-64.so.2 --library-path /home/ctf /home/ctf/sigap",stderr
