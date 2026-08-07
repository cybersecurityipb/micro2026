#!/usr/bin/env bash
set -Eeuo pipefail

# GZCTF injects the per-team dynamic flag at CONTAINER START via GZCTF_FLAG.
# Keep FLAG as a compatibility alias for the Flask app / local testing.
if [[ -n "${GZCTF_FLAG:-}" ]]; then
    export FLAG="$GZCTF_FLAG"
elif [[ -n "${FLAG:-}" ]]; then
    export FLAG
else
    echo "[entrypoint] ERROR: GZCTF_FLAG (or FLAG for local testing) is not set." >&2
    exit 1
fi

# One token must be shared by the Flask app and the admin bot. Generate it at
# runtime so it is never baked into the image or repository.
if [[ -z "${ADMIN_TOKEN:-}" || "${ADMIN_TOKEN:-}" == "changeme" ]]; then
    ADMIN_TOKEN="$(python3 -c 'import secrets; print(secrets.token_hex(32))')"
    export ADMIN_TOKEN
fi

export WEB_HOST="${WEB_HOST:-http://127.0.0.1:5000}"
export BOT_URL="${BOT_URL:-http://127.0.0.1:3000/visit}"
export BOT_BIND="${BOT_BIND:-127.0.0.1}"

echo "[entrypoint] starting web on 0.0.0.0:5000"
/srv/venv/bin/gunicorn --preload -w 2 -b 0.0.0.0:5000 --timeout 30 --access-logfile - --error-logfile - app:app --chdir /srv/app &
WEB_PID=$!

echo "[entrypoint] starting admin bot on ${BOT_BIND}:3000"
env -u GZCTF_FLAG -u FLAG node /srv/bot/bot.js &
BOT_PID=$!

cleanup() {
    trap - TERM INT EXIT
    kill -TERM "$WEB_PID" "$BOT_PID" 2>/dev/null || true
    wait "$WEB_PID" 2>/dev/null || true
    wait "$BOT_PID" 2>/dev/null || true
}
trap cleanup TERM INT EXIT

# If either service dies, stop the whole challenge container. GZCTF can then
# restart/recreate it instead of leaving a half-broken instance alive.
set +e
wait -n "$WEB_PID" "$BOT_PID"
STATUS=$?
set -e

echo "[entrypoint] one service exited (status=${STATUS}); stopping container" >&2
exit "$STATUS"
