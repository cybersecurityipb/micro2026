#!/usr/bin/env python3
from pwn import *
import itertools
from chall import prabsky69

def solve():
    r = remote("chall.itfestmicroipb.web.id", 31129)
    
    r.recvuntil(b"TOKEN SUBSIDI: ")
    token_hex = r.recvline().strip().decode()
    token = int(token_hex, 16)
    
    payload_0 = (token >> 40) & 0xFFFFFF
    tag_0 = token & 0xFFFFFFFFFF
    
    log.info(f"Token Subsidi Diterima : {token_hex}")
    
    log.info("Mengekstrak affine matrix (40x40) secara lokal...")
    c = prabsky69(0, payload_0)
    target = tag_0 ^ c
    
    matrix = []
    for i in range(40):
        matrix.append(prabsky69(1 << i, payload_0) ^ c)
        
    augmented = []
    for row_idx in range(40):
        row_val = 0
        for col_idx in range(40):
            bit = (matrix[col_idx] >> row_idx) & 1
            row_val |= (bit << col_idx)
        
        target_bit = (target >> row_idx) & 1
        row_val |= (target_bit << 40)
        augmented.append(row_val)
        
    log.info("Menjalankan RREF...")
    row = 0
    pivot_cols = []
    free_cols = []
    
    for col in range(40):
        pivot_row = -1
        for i in range(row, 40):
            if (augmented[i] >> col) & 1:
                pivot_row = i
                break
                
        if pivot_row != -1:
            augmented[row], augmented[pivot_row] = augmented[pivot_row], augmented[row]
            for i in range(40):
                if i != row and ((augmented[i] >> col) & 1):
                    augmented[i] ^= augmented[row]
            pivot_cols.append(col)
            row += 1
        else:
            free_cols.append(col)
            
    possible_secrets = []
    for free_vals in itertools.product([0, 1], repeat=len(free_cols)):
        secret_bits = [0] * 40
        
        for i, col in enumerate(free_cols):
            secret_bits[col] = free_vals[i]
            
        for row_idx, p_col in enumerate(pivot_cols):
            val = (augmented[row_idx] >> 40) & 1
            for i, f_col in enumerate(free_cols):
                if (augmented[row_idx] >> f_col) & 1:
                    val ^= free_vals[i]
            secret_bits[p_col] = val
            
        candidate = sum((secret_bits[i] << i) for i in range(40))
        possible_secrets.append(candidate)
        
    log.success(f"Ditemukan {len(possible_secrets)} kemungkinan secret valid.")
    
    log.info("Memasukkan token subsidi (10 kWh)...")
    r.recvuntil(b"prabsky@meteran:~$ ")
    r.sendline(b"1")
    r.recvuntil(b"Input Token (hex) > ")
    r.sendline(token_hex.encode())
    
    target_kwh = 10000
    for idx, sec in enumerate(possible_secrets):
        target_payload = (target_kwh << 10) | (99 + idx)
        target_token = (target_payload << 40) | prabsky69(sec, target_payload)
        
        log.info(f"Mencoba kandidat secret {idx+1}/{len(possible_secrets)}... (Token: {target_token:016x})")
        r.recvuntil(b"prabsky@meteran:~$ ")
        r.sendline(b"1")
        r.recvuntil(b"Input Token (hex) > ")
        r.sendline(hex(target_token)[2:].encode())
        
        response = r.recvline().decode() + r.recvline().decode()
        if "JEBOL" in response or "BERHASIL" in response:
            log.success("BINGO! Token valid, secret terkonfirmasi.")
            break
            
    r.interactive()

if __name__ == '__main__':
    solve()
