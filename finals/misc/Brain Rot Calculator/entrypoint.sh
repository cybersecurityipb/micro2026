#!/bin/sh
set -eu

FLAG_VALUE="${GZCTF_FLAG:-${FLAG:-}}"

if [ -z "$FLAG_VALUE" ]; then
    echo "error: GZCTF_FLAG is empty or was not injected" >&2
    exit 1
fi

if [ "${#FLAG_VALUE}" -gt 127 ]; then
    echo "error: dynamic flag exceeds 127 characters" >&2
    exit 1
fi

umask 077
printf '%s' "$FLAG_VALUE" > /tmp/.brain-rot-flag
chmod 0400 /tmp/.brain-rot-flag
unset GZCTF_FLAG
unset FLAG
unset FLAG_VALUE

exec socat -T 120 TCP-LISTEN:9999,reuseaddr,fork,nodelay,max-children=32 EXEC:/home/ctfuser/calculator,stderr
