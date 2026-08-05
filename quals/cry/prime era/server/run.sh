#!/bin/sh

set -eu

exec timeout \
    --foreground \
    --signal=TERM \
    --kill-after=5s \
    300s \
    python3 -u /app/chall.py
