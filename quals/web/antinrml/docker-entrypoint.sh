#!/bin/sh

set -eu

FLAG_PATH="${FLAG_FILE:-/tmp/.antinrml-flag}"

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

exec "$@"
