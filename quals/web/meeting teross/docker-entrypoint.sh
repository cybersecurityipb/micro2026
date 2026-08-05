#!/bin/sh
set -eu

if [ -z "${GZCTF_FLAG:-}" ]; then
    echo "warning: GZCTF_FLAG is not set — falling back to FLAG / the" >&2
    echo "         hardcoded local-dev flag in config.js. This is" >&2
    echo "         expected for local testing, but must NOT happen on" >&2
    echo "         the live GZCTF deployment (Dynamic Container mode" >&2
    echo "         injects GZCTF_FLAG automatically — if you see this" >&2
    echo "         warning there, check the challenge's container type)." >&2
fi

exec "$@"
