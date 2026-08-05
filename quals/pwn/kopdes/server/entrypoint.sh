#!/bin/sh
set -eu

flag="${GZCTF_FLAG:-${FLAG:-}}"
if [ -z "$flag" ]; then
    echo "error: GZCTF_FLAG is empty or was not injected" >&2
    exit 1
fi

umask 077
printf '%s' "$flag" > /tmp/.kopdes-master-flag
unset flag GZCTF_FLAG FLAG

# The binary unlinks .flag_value during startup. A single-child wrapper
# recreates it for every connection without keeping the secret in /proc/*/environ.
exec socat \
    TCP-LISTEN:9999,reuseaddr,fork,max-children=1 \
    EXEC:"timeout -s KILL 120 /usr/local/bin/kopdes-run",stderr
