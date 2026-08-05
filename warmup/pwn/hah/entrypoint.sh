#!/bin/sh
set -e

# GZCTF akan set environment variable GZCTF_FLAG saat container di-spawn
# untuk peserta tertentu (dynamic per-team flag).
if [ -n "$GZCTF_FLAG" ]; then
    echo "$GZCTF_FLAG" > /flag.txt
else
    echo "ITFest26{this_is_a_placeholder_flag_set_GZCTF_FLAG_env}" > /flag.txt
fi
chmod 444 /flag.txt
chown root:root /flag.txt

# jalankan sebagai user non-root "ctf" (drop privilege dari root)
exec su -s /bin/sh ctf -c 'exec socat -T60 TCP-LISTEN:9999,reuseaddr,fork EXEC:"/home/ctf/vuln",stderr'
