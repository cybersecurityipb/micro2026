#!/bin/bash

set -euo pipefail

# ---------------------------------------------------------------------------
# Validate environment
# ---------------------------------------------------------------------------

if [ -z "${GZCTF_FLAG:-}" ]; then
    echo "error: GZCTF_FLAG is empty or was not injected" >&2
    exit 1
fi

# Switch to the challenge directory.
cd "$(dirname "$0")"

# ---------------------------------------------------------------------------
# Create a temporary working directory
# ---------------------------------------------------------------------------

TMP_DIR="$(mktemp -d /tmp/qemu_env_XXXXXX)"
trap 'rm -rf "$TMP_DIR"' EXIT

cp bzImage "$TMP_DIR/"
cp initramfs.cpio.gz "$TMP_DIR/"

cd "$TMP_DIR"

# ---------------------------------------------------------------------------
# Patch the dynamic flag into the initramfs
# ---------------------------------------------------------------------------

mkdir rootfs
cd rootfs

gzip -dc ../initramfs.cpio.gz | cpio -idm --quiet 2>/dev/null

printf "%s" "$GZCTF_FLAG" > flag

# Rebuild the initramfs while preserving the desired ownership and permissions
# for /flag.
fakeroot sh -c '
    chown 0:0 flag
    chmod 400 flag

    find . -print0 \
        | cpio --null -ov --format=newc 2>/dev/null \
        | gzip -9 > ../initramfs_patched.cpio.gz
'

cd ..
rm -rf rootfs

unset GZCTF_FLAG

# ---------------------------------------------------------------------------
# Launch QEMU
# ---------------------------------------------------------------------------

exec timeout --foreground 120 /usr/bin/qemu-system-x86_64 \
    -cpu qemu64 \
    -m 64M \
    -smp 1 \
    -nographic \
    -monitor /dev/null \
    -no-reboot \
    -kernel bzImage \
    -initrd initramfs_patched.cpio.gz \
    -append "console=ttyS0 quiet loglevel=3 panic=1"
