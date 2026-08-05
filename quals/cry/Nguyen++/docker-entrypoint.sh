#!/bin/sh
set -eu

if [ -z "${GZCTF_FLAG:-}" ]; then
    echo "error: GZCTF_FLAG is empty or was not injected" >&2
    exit 1
fi

umask 077
printf '%s' "$GZCTF_FLAG" > /tmp/.nguyen-flag
unset GZCTF_FLAG

exec "$@"
