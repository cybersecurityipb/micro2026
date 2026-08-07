#!/bin/sh
set -eu

# GZCTF injects the per-team flag as GZCTF_FLAG. Fall back to FLAG (useful
# for local `docker run -e FLAG=...` testing) and finally a dummy flag so
# the container never fails to boot.
export FLAG="${GZCTF_FLAG:-${FLAG:-ITFest2026{dummy}}}"

# Random per-instance admin session secret (no need to configure this via
# GZCTF env vars -- every container gets its own).
export ADMIN_TOKEN="${ADMIN_TOKEN:-$(openssl rand -hex 16)}"

exec /usr/bin/supervisord -c /etc/supervisor/conf.d/supervisord.conf
