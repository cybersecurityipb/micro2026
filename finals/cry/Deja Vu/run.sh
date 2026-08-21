#!/bin/sh
set -eu
exec timeout 150 python3 -u /app/chall.py
