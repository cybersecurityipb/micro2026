#!/bin/bash

set -euo pipefail

FLAG_PATH="/tmp/.broken-flag"

if [ ! -s "$FLAG_PATH" ]; then
    echo "error: dynamic flag file is unavailable" >&2
    exit 1
fi

cd "$(dirname "$0")"

TMP_DIR="$(mktemp -d /tmp/qemu_env_XXXXXX)"
trap 'rm -rf "$TMP_DIR"' EXIT

cp bzImage "$TMP_DIR/bzImage"

# Jangan extract/repack initramfs asli karena akan merusak metadata,
# permission executable, device nodes, dan SUID binary.
cp initramfs.cpio.gz "$TMP_DIR/initramfs_patched.cpio.gz"

mkdir "$TMP_DIR/overlay"
cat "$FLAG_PATH" > "$TMP_DIR/overlay/flag"

# Tambahkan hanya /flag sebagai overlay cpio kedua. GNU cpio bisa menulis
# metadata owner root langsung ke archive, jadi tidak perlu fakeroot.
(
    cd "$TMP_DIR/overlay"

    chmod 0400 flag
    printf "flag\0" \
        | cpio --null --create --format=newc --owner=0:0 --quiet \
        | gzip -9 >> ../initramfs_patched.cpio.gz
)

exec timeout --foreground 180 /usr/bin/qemu-system-x86_64 \
    -cpu qemu64 \
    -m 64M \
    -smp 1 \
    -nographic \
    -monitor /dev/null \
    -no-reboot \
    -kernel "$TMP_DIR/bzImage" \
    -initrd "$TMP_DIR/initramfs_patched.cpio.gz" \
    -append "console=ttyS0 panic=1"
