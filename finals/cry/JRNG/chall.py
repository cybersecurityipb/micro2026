#!/usr/bin/env python3
import os
import sys
from Crypto.Util.number import getPrime, bytes_to_long

sys.stdout.reconfigure(line_buffering=True)

def read_flag():
    flag_file = os.environ.get("FLAG_FILE")
    if not flag_file:
        raise RuntimeError("FLAG_FILE is not set")
    with open(flag_file, "r", encoding="utf-8") as f:
        flag = f.read().strip()
    if not flag:
        raise RuntimeError("dynamic flag file is empty")
    return flag

FLAG = read_flag()

def main():
    p = getPrime(256)
    k = bytes_to_long(os.urandom(32)) % p
    s0 = bytes_to_long(os.urandom(32)) % p
    
    state = s0
    for _ in range(1337):
        state = (pow(state + k, 3, p) - k) % p
        
    print("=== JRNG AUTHENTICATION PORTAL ===")
    print(f"[*] Auth Challenge : {state}")
    print("[*] Status         : Awaiting admin seed...\n")
    
    calls = 0
    
    while True:
        print(f"[1] Oracle ({4 - calls}/4) | [2] Login | [3] Exit")
        try:
            choice = input("> ")
            if choice == '1':
                if calls >= 4:
                    print("[!] Rate limit exceeded.\n")
                    continue
                    
                x = int(input("x = "))
                res = (pow(x + k, 3, p) - k) % p
                print(f"f(x) = {res}\n")
                calls += 1
                
            elif choice == '2':
                guess = int(input("Seed = "))
                if guess == s0:
                    print(f"\n[+] Authentication successful. Welcome, Admin.")
                    print(f"[+] {FLAG}\n")
                else:
                    print("\n[!] ACCESS DENIED. Intrusion logged.")
                break
                
            elif choice == '3':
                break
                
            else:
                print("[!] Invalid.\n")
                
        except Exception:
            print("\n[!] Error.")
            break

if __name__ == '__main__':
    main()
