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

FLAG_FILE="${FLAG_FILE:-/tmp/.shadow-office-flag}"
umask 077
printf '%s' "$GZCTF_FLAG" > "$FLAG_FILE"
export FLAG_FILE
unset GZCTF_FLAG

# Generate a fresh, random JWT signing secret for this container instance.
# Prevents the shipped default secret (or any other team's secret) from
# being reused/guessed across instances.
export JWT_SECRET="$(head -c 32 /dev/urandom | od -An -tx1 | tr -d ' \n')"

exec "$@"
