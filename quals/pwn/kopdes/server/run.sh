#!/bin/sh
set -eu

umask 077
cp /tmp/.kopdes-master-flag /home/ctfuser/.flag_value
chmod 0600 /home/ctfuser/.flag_value
cd /home/ctfuser

exec /opt/kopdes/kopdes
