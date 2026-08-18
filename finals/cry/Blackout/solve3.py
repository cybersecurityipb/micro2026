#!/usr/bin/env python3
from pwn import *
from collections import defaultdict

from chall import prabsky69

def solve():
    context.log_level = 'info'
    r = process(['python3', 'chall.py']) 
    
    r.recvuntil(b"TOKEN SUBSIDI: ")
    token_sub = int(r.recvline().strip().decode(), 16)
    
    payload_sub = (token_sub >> 40) & 0xFFFFFF
    tag_sub = token_sub & 0xFFFFFFFFFF
    
    log.info(f"Target Payload : {hex(payload_sub)}")
    log.info(f"Target Tag     : {hex(tag_sub)}")
  
    C = prabsky69(0, payload_sub)

    log.info("Phase 1: Precomputing S_hi (1.048.576 iterasi)... Sabar, Python lagi kerja!")
    lookup = defaultdict(list)
    
    for s_hi in range(1 << 20):
        s_hi_shifted = s_hi << 20
        val = prabsky69(s_hi_shifted, payload_sub) ^ C ^ tag_sub
        lookup[val].append(s_hi_shifted)
        
        if s_hi > 0 and s_hi % 250000 == 0:
            log.info(f"... Phase 1 progress: {s_hi} / 1048576")

    log.info("Phase 2: Matching S_lo and gathering ALL candidates...")
    candidates = []
    
    for s_lo in range(1 << 20):
        val = prabsky69(s_lo, payload_sub)
        
        if val in lookup:
            for s_hi_shifted in lookup[val]:
                candidates.append(s_hi_shifted | s_lo)
                
        if s_lo > 0 and s_lo % 250000 == 0:
            log.info(f"... Phase 2 progress: {s_lo} / 1048576")
                
    log.success(f"Found {len(candidates)} candidate secrets from Null Space!")

    target_kwh = 10000
    payload_new = (target_kwh << 10) | 0x3FF
    
    log.info(f"Phase 3: Bruteforcing {len(candidates)} tokens to server...")
    
    for i, secret in enumerate(candidates):
        tag_new = prabsky69(secret, payload_new)
        token_new = (payload_new << 40) | tag_new
        
        r.sendlineafter(b"prabsky@meteran:~$ ", b"1")
        r.sendlineafter(b"Input Token (hex) > ", hex(token_new)[2:].encode())
        
        resp = b""
        while True:
            line = r.recvline(timeout=1)
            resp += line
            if b"ERROR" in line or b"ITFest" in line or line == b"":
                break
                
        if b"ERROR" not in resp:
            log.success(f"\n[+] BOOM! TRUE SECRET FOUND: {hex(secret)}")
            log.success(f"[+] FORGED TOKEN (10000 kWh): {hex(token_new)}")
            print(resp.decode('utf-8', errors='ignore'))
            r.interactive()
            break
            
        if (i + 1) % 500 == 0:
            log.info(f"Tried {i + 1}/{len(candidates)} tokens...")
            
    else:
        log.error("True secret not found in candidates!")

if __name__ == '__main__':
    solve()
