#!/bin/sh
# entrypoint.sh — bungkus socat supaya flag TIDAK bocor di /proc/<pid>/environ.
#
# Masalah asli: `docker run -e GZCTF_FLAG=...` membuat socat (PID 1) mewarisi
# GZCTF_FLAG, dan setiap fork child kopdes juga mewarisinya -> flag terbaca
# dari /proc/<pid>/environ. Ini bocor keamanan (terutama kalau player dapat
# RCE ringan atau baca /proc).
#
# Solusi: socat dijalankan TANPA env flag. File khusus /flag.env dibuat oleh
# CMD/shell di bawah dengan value flag (dibaca dari env GZCTF_FLAG yang eksis
# saat start shell), lalu env GZCTF_FLAG di-unset DARI proses init shell
# SEBELUM socat start. Dengan begitu tidak ada proses yang menyimpan flag di
# environ-nya. Child kopdes nanti membaca /flag.env saat start.

# Baca flag dari environment shell-start (hanya hidup di proses pembungkus ini),
# tulis ke file, lalu UNSET dari environment agar tidak ikut ke socat/child.
: "${GZCTF_FLAG:-$FLAG}"   # default kosong bila keduanya tak ada
if [ -n "$GZCTF_FLAG" ]; then
    printf '%s' "$GZCTF_FLAG" > /home/ctfuser/.flag_value
    chmod 600 /home/ctfuser/.flag_value
    unset GZCTF_FLAG FLAG
fi

# Jalankan socat polos tanpa env flag. Binary membaca /home/ctfuser/.flag_value
# (lihat flag.c: GZCTF_FLAG_file) lalu file dihapus/di-unset dari dirinya.
exec socat TCP-LISTEN:9999,reuseaddr,fork EXEC:/home/ctfuser/calculator,stderr
