#!/bin/sh
set -eu

if [ -z "${GZCTF_FLAG:-}" ]; then
    echo "error: GZCTF_FLAG is empty or was not injected" >&2
    exit 1
fi

# The app reads its flag from FLAG (see src/config.js). Map the GZCTF-supplied
# variable across, then drop the original name so it doesn't linger twice.
export FLAG="$GZCTF_FLAG"
unset GZCTF_FLAG

# Generate a fresh, random JWT signing secret for this container instance.
# Prevents the shipped default secret (or any other team's secret) from
# being reused/guessed across instances.
export JWT_SECRET="$(head -c 32 /dev/urandom | od -An -tx1 | tr -d ' \n')"

# /app/data is tmpfs-mounted with uid=10001,gid=10001,mode=1777 baked into
# the mount options themselves (see compose.yaml), so it's already owned by
# shadowoffice and writable the moment it's mounted -- no chown/chmod
# needed (and none attempted here, since root isn't the owner at this
# point and we deliberately don't grant CAP_FOWNER).

exec setpriv \
    --reuid=shadowoffice \
    --regid=shadowoffice \
    --init-groups \
    --no-new-privs \
    "$@"
