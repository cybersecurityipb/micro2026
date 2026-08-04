#!/bin/sh
set -eu

if [ -z "${GZCTF_FLAG:-}" ]; then
    echo "error: GZCTF_FLAG is empty or was not injected" >&2
    exit 1
fi

# Do not bake the flag into an image layer. GZCTF injects it only when the
# per-team container starts.
umask 077
printf '%s\n' "$GZCTF_FLAG" > /flag.txt
chown root:root /flag.txt
chmod 0444 /flag.txt

# The service does not need to retain the flag in its environment.
unset GZCTF_FLAG

exec setpriv \
    --reuid=oktagram \
    --regid=oktagram \
    --init-groups \
    --no-new-privs \
    "$@"
