#!/bin/sh
set -e
TARGET="${1:-http://localhost:3000}"
curl -s $TARGET \
  -H 'x-middleware-subrequest: src/middleware:src/middleware:src/middleware:src/middleware:src/middleware'
