#!/bin/sh

# Avoid leaving crash dumps or participant input behind in the container.
ulimit -c 0
INFILE="$(mktemp /tmp/oktagram-input.XXXXXX)" || exit 1
trap 'rm -f "$INFILE"' EXIT HUP INT TERM

# Read at most 16 MiB. The short idle timeout also supports nc clients that do
# not send TCP FIN after piping their exploit.
read_status=0
timeout 3 dd bs=4096 count=4096 status=none > "$INFILE" 2>/dev/null \
    || read_status=$?

# timeout(1) returns 124 after the expected idle timeout.
if [ "$read_status" -ne 0 ] && [ "$read_status" -ne 124 ]; then
    exit "$read_status"
fi

/home/oktagram/d8 \
    --maglev \
    --allow-natives-syntax \
    /home/oktagram/oktagram.js < "$INFILE"
