#!/usr/bin/bash
INFILE=$(mktemp)
timeout 3 dd bs=4096 count=4096 status=none 2>/dev/null > "$INFILE"
exec ./d8 --maglev --allow-natives-syntax oktagram.js < "$INFILE"
