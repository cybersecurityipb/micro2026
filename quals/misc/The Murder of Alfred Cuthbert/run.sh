#!/bin/sh

set -eu

# One fresh oracle process per TCP connection. The source challenge is fully
# interactive and does not need GZCTF_FLAG or any per-team flag injection.
exec timeout \
    --foreground \
    --signal=TERM \
    --kill-after=5s \
    300s \
    python3 -u /app/main.py
