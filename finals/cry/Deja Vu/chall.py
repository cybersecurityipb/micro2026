import random
import os
from Crypto.Util.number import *
from math import gcd

class AECF:
    def __init__(self, g=2):
        while True:
            p = getPrime(512)
            q = getPrime(512)
            if p != q:
                break

        self.g = g
        n = p * q
        self.n2 = n**2
        self.tot = n * (p - 1) * (q - 1)

        while True:
            self.k = random.randrange(2, self.n2 - 1)
            if gcd(self.k, self.n2) == 1:
                break

        while True:
            self.e = random.randrange(2, self.tot - 1)
            if gcd(self.e, self.tot) == 1:
                break

        self.d = pow(self.e, -1, self.tot)
        self.l = random.randrange(1, self.n2 - 1)
        self.beta = pow(self.g, self.l, self.n2)

    def pub_key(self):
        return (self.n2, self.e, self.beta)
    
    def encrypt_and_sign(self, pt, pub):
        n2, e, beta = pub
        m = bytes_to_long(pt)

        r = pow(self.k, e, n2) % n2
        s = (m + self.k) * pow(beta, self.l, n2) % n2

        return r, s

    def decrypt_and_verify(self, r, s, beta):
        k = pow(r, self.d, self.n2)
        Z = pow(beta, self.l, self.n2)
        m = (s * inverse(Z, self.n2) - k) % self.n2
        return long_to_bytes(m)

def read_flag():
    flag_file = os.environ.get("FLAG_FILE")
    if not flag_file:
        raise RuntimeError("FLAG_FILE is not set")
    with open(flag_file, "rb") as f:
        flag = f.read().strip()
    if not flag:
        raise RuntimeError("dynamic flag file is empty")
    return flag

FLAG = read_flag()
bob = AECF()

enc_flag = bob.encrypt_and_sign(FLAG, bob.pub_key())
assert bob.decrypt_and_verify(*enc_flag, bob.beta) == FLAG

print("Ciphertext:", enc_flag)
print("Bob pub key:", bob.pub_key())

for _ in range(2):
    print("\n" + "="*40)
    print("Gimme your own pub key")
    try:
        e = int(input("Your pub e: "))
        beta = int(input("Your pub beta: "))
        message = input("Message you want to encrypt and sign: ")

        c = bob.encrypt_and_sign(message.encode(), (bob.n2, e, beta))
        print("Your ciphertext:", c)

    except Exception as e:
        print(e)
        break
