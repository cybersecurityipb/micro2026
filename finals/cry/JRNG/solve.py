#!/usr/bin/env python3
from pwn import *
from Crypto.Util.number import isPrime

context.log_level = 'info'

def solve():
    while True:
        r = remote("chall.itfestmicroipb.web.id", 30103)
        
        r.recvuntil(b"[*] Auth Challenge : ")
        s_1337 = int(r.recvline().strip())
        
        def query(x):
            r.sendlineafter(b"> ", b"1")
            r.sendlineafter(b"x = ", str(x).encode())
            r.recvuntil(f"f(x) = ".encode())
            return int(r.recvline().strip())
            
        log.info("Extracting Oracle outputs (x = 0, 1, 2, 3)...")
        O = [query(i) for i in range(4)]
        
        V = O[3] - 3*O[2] + 3*O[1] - O[0]
        diff = V - 6
        
        p = None
        for c in range(1, 1000):
            if diff % c == 0 and isPrime(abs(diff // c)):
                p = abs(diff // c)
                break
                
        if not p:
            log.error("Failed to recover prime p! Diff is too weird.")
            r.close()
            return
            
        log.success(f"Recovered Hidden p = {p}")
        
        if (p - 1) % 3 == 0:
            log.warn("(p-1) habis dibagi 3. Reconnecting untuk gacha Prime baru...")
            r.close()
            continue
            
        delta2 = (O[2] - 2*O[1] + O[0]) % p
        k = ((delta2 - 6) * pow(6, -1, p)) % p
        log.success(f"Recovered Shift k = {k}")
        
        E = pow(3, 1337, p - 1)
        D = pow(E, -1, p - 1)
        s_0 = (pow(s_1337 + k, D, p) - k) % p
        
        log.success(f"Genesis Seed = {s_0}")
        
        r.sendlineafter(b"> ", b"2")
        r.sendlineafter(b"Seed = ", str(s_0).encode())
        print(r.recvall(timeout=1).decode())
        break

if __name__ == '__main__':
    solve()
