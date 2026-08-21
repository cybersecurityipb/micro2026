from pwn import *
from Crypto.Util.number import *

#r = process(['python3', 'set.py'])
r = remote("chall.itfestmicroipb.web.id", 31362)

r.recvuntil(b'Ciphertext: ')
enc_r, enc_s = eval(r.recvline().strip())

r.recvuntil(b'key: ')
n2, bob_e, bob_beta = eval(r.recvline().strip())

m1 = b"AAAA"
m1_int = bytes_to_long(m1)

r.sendlineafter(b'e: ', b'65537')
r.sendlineafter(b'beta: ', str(bob_beta).encode())
r.sendlineafter(b'sign: ', m1)

r.recvuntil(b'ciphertext: ')
_, s1 = eval(r.recvline().strip())

m2 = b"BBBB"
m2_int = bytes_to_long(m2)

r.sendlineafter(b'e: ', b'65537')
r.sendlineafter(b'beta: ', str(bob_beta).encode())
r.sendlineafter(b'sign: ', m2)

r.recvuntil(b'ciphertext: ')
_, s2 = eval(r.recvline().strip())

s_diff = (s1 - s2) % n2
m_diff = (m1_int - m2_int) % n2
Z = (s_diff * inverse(m_diff, n2)) % n2

k = ((s1 * inverse(Z, n2)) - m1_int) % n2

flag_int = ((enc_s * inverse(Z, n2)) - k) % n2

print(long_to_bytes(int(flag_int)).decode())
