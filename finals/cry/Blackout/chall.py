#!/usr/bin/env python3
import os
import sys

def prabsky69(secret, payload):
    rot_a = [3, 7, 11, 13, 17, 19, 23, 29, 31, 37, 1, 5]
    rot_b = [5, 11, 17, 23, 31, 3, 7, 13, 19, 29, 37, 1]
    rc = [0x5A, 0xC3, 0x96, 0x18, 0x4B, 0x2D, 0x7E, 0x81, 0x3C, 0xA5, 0xF0, 0x69]

    a = secret & 0xFFFFFFFFFF
    b = ((payload << 16) ^ (payload >> 8) ^ 0xDEADBEEF) & 0xFFFFFFFFFF

    for i in range(12):
        p_bit_1 = (payload >> ((2 * i) % 24)) & 3
        p_bit_2 = (payload >> ((2 * i + 1) % 24)) & 7
        
        r1 = (rot_a[i] + p_bit_1) % 40
        r2 = (rot_b[i] + p_bit_2) % 40

        a ^= ((b << r1) | (b >> (40 - r1))) & 0xFFFFFFFFFF
        b ^= ((a << r2) | (a >> (40 - r2))) & 0xFFFFFFFFFF

        a_shift = (a << 1) & 0xFFFFFFFFFF
        a = (a_shift ^ 0x29 if (a >> 39) & 1 else a_shift) ^ rc[i]
        
        b_shift = (b << 1) & 0xFFFFFFFFFF
        b = b_shift ^ 0x29 if (b >> 39) & 1 else b_shift

        if (payload >> (i % 24)) & 1:
            r3 = (7 * i + 3) % 40
            a ^= ((b << r3) | (b >> (40 - r3))) & 0xFFFFFFFFFF

        if ((payload >> ((i + 7) % 24)) & 1) ^ (i & 1):
            a, b = b, a

    final_b_rot = ((b << 1) | (b >> 39)) & 0xFFFFFFFFFF
    return (a ^ final_b_rot ^ (b >> 2) ^ 0xC0DEC0FFEE) & 0xFFFFFFFFFF

def get_flag():
    flag_file = os.environ.get("FLAG_FILE")
    if not flag_file:
        raise RuntimeError("FLAG_FILE is not set")
    with open(flag_file, "r", encoding="utf-8") as f:
        flag = f.read().strip()
    if not flag:
        raise RuntimeError("dynamic flag file is empty")
    return flag

def main():
    os.system('cls' if os.name == 'nt' else 'clear')
    
    secret = int.from_bytes(os.urandom(5), 'big') & 0xFFFFFFFFFF
    
    total_kwh = 0
    used_tokens = set()
    
    token_subsidi = (((10 << 10) | 1) << 40) | prabsky69(secret, (10 << 10) | 1)
    
    print("=====================================")
    print("|    SYSTEM BOOT...                 |")
    print("|    METERAN LISTRIK PRABSKY V2.1   |")
    print("=====================================\n")
    print("[!] Info: Sebagai kompensasi gangguan jaringan,")
    print("[!] Anda mendapat token subsidi 10 kWh.")
    print(f"[!] TOKEN SUBSIDI: {token_subsidi:016x}\n")
    
    while True:
        print("=====================================")
        print("|      METERAN LISTRIK PRABSKY      |")
        print("|      ID: 8842-ITFEST-2026         |")
        print("|-----------------------------------|")
        print(f"|  SISA SALDO : {total_kwh:10} kWh  |")
        print("|  STATUS     : AKTIF               |")
        print("=====================================")
        print("1. Masukkan Token Listrik")
        print("2. Keluar\n")
        
        try:
            choice = input("prabsky@meteran:~$ ").strip()
            
            if choice == '1':
                user_token = int(input("Input Token (hex) > ").strip(), 16)
                
                if user_token in used_tokens:
                    print("\n[X] ERROR: Token sudah pernah digunakan!\n")
                    continue
                
                user_payload = (user_token >> 40) & 0xFFFFFF
                user_tag = user_token & 0xFFFFFFFFFF
                user_kwh = user_payload >> 10
                
                if prabsky69(secret, user_payload) == user_tag:
                    used_tokens.add(user_token)
                    total_kwh += user_kwh
                    
                    print(f"\n[+] BERHASIL: Token diterima. Saldo bertambah {user_kwh} kWh.\n")
                    
                    if total_kwh >= 10000:
                        print("=====================================")
                        print(f"|  SISA SALDO : {total_kwh:10} kWh  |")
                        print("=====================================")
                        print("[$] PERINGATAN: OVERLOAD DAYA TERDETEKSI!")
                        print("[$] Server datacenter mulai booting...")
                        print(f"\nFLAG: {get_flag()}\n")
                        sys.exit(0)
                    else:
                        print("[!] Kapasitas daya masih kurang untuk menghidupkan datacenter! Butuh >= 10000 kWh.\n")
                else:
                    print("\n[X] ERROR: Signature tidak valid / Token Corrupt!\n")
                    
            elif choice == '2':
                print("Disconnecting...")
                break
                
        except ValueError:
            print("\n[X] Input harus berupa format hex yang valid.\n")
        except Exception:
            print("\n[X] Fatal Error: Core dumped.\n")
            break

if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
