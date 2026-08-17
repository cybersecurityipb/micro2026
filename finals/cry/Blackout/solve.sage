#!/usr/bin/env sage
import os
os.environ['PWNLIB_NOTERM'] = '1'
os.environ['TERM'] = 'linux'

from pwn import *
from chall import prabsky69

context.log_level = 'info'

def int_to_vec(val, bits=40):
    return vector(GF(2), [(val >> i) & 1 for i in range(bits)])

def vec_to_int(vec):
    return sum(int(v) << i for i, v in enumerate(vec))

def solve():
    r = process(['python3', 'chall.py'])
    
    r.recvuntil(b"TOKEN SUBSIDI: ")
    token = int(r.recvline().strip().decode(), 16)
    
    payload_0 = (token >> 40) & 0xFFFFFF
    tag_0 = token & 0xFFFFFFFFFF
    
    log.info(f"Target Token : {token:016x}")
    log.info(f"Payload      : {payload_0:x}")
    log.info(f"Tag          : {tag_0:x}")
    
    c = prabsky69(0, payload_0)
    
    target = tag_0 ^^ c
    cols = [int_to_vec(prabsky69(1 << i, payload_0) ^^ c, 40) for i in range(40)]
    
    A = matrix(GF(2), cols).transpose()
    b = int_to_vec(target, 40)
    
    log.info(f"Matrix Rank  : {A.rank()}/40")
    
    try:
        x0 = A.solve_right(b)
    except ValueError:
        log.failure("System is inconsistent. No solution found.")
        return

    possible_secrets = [vec_to_int(x0 + null_vec) for null_vec in A.right_kernel()]
    log.success(f"Extracted {len(possible_secrets)} valid secret candidate(s).")
    
    r.recvuntil(b"prabsky@meteran:~$ ")
    r.sendline(b"1")
    r.recvuntil(b"Input Token (hex) > ")
    r.sendline(hex(token)[2:].encode())
    
    target_kwh = 10000
    for idx, sec in enumerate(possible_secrets):
        target_payload = (target_kwh << 10) | (99 + idx)
        target_token = (target_payload << 40) | prabsky69(sec, target_payload)
        
        log.info(f"Injecting candidate {idx+1}/{len(possible_secrets)} -> {target_token:016x}")
        
        r.recvuntil(b"prabsky@meteran:~$ ")
        r.sendline(b"1")
        r.recvuntil(b"Input Token (hex) > ")
        r.sendline(hex(target_token)[2:].encode())
        
        resp = r.recvline().decode() + r.recvline().decode()
        if "JEBOL" in resp or "BERHASIL" in resp:
            log.success("Exploit successful. Server compromised.")
            break
            
    r.interactive()

if __name__ == '__main__':
    solve()