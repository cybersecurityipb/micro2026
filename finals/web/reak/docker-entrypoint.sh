#!/bin/sh
set -e
export FLAG="${FLAG:-ITFest26{FLAG_NOT_SET_ON_SERVER}}"
export ADMIN_TOKEN="${ADMIN_TOKEN:-hb_$(head -c16 /dev/urandom | od -An -tx1 | tr -d ' \n')}"
exec node server.js
