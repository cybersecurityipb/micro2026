#!/usr/bin/env python3

import hashlib
import hmac
import json
import secrets
import sys

P = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
G = (
    0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
    0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8,
)

LOW_BITS = 128
WEAK_SAMPLES = 4
DECOY_SAMPLES = 2

def point_add(left, right):
    if left is None:
        return right

    if right is None:
        return left
    
    x1, y1 = left
    x2, y2 = right
    
    if x1 == x2 and (y1 + y2) % P == 0:
        return None
    
    if left == right:
        slope = (3 * x1 * x1) * pow(2 * y1, -1, P)
    else:
        slope = (y2 - y1) * pow(x2 - x1, -1, P)
    
    slope %= P
    x3 = (slope * slope - x1 - x2) % P
    
    return x3, (slope * (x1 - x3) - y1) % P

def scalar_mult(value: int, point: tuple[int, int]):
    result = None
    addend = point
    while value:
        if value & 1:
            result = point_add(result, addend)
        addend = point_add(addend, addend)
        value >>= 1
    return result

def compress(point: tuple[int, int]) -> str:
    x, y = point
    return (b"\x02" if y % 2 == 0 else b"\x03").hex() + x.to_bytes(32, "big").hex()

def sign(message: bytes, private_key: int, nonce: int) -> dict[str, str]:
    digest = hashlib.sha256(message).digest()
    h = int.from_bytes(digest, "big")
    r = scalar_mult(nonce, G)[0] % N
    s = (pow(nonce, -1, N) * (h + r * private_key)) % N
    if r == 0 or s == 0:
        raise RuntimeError
    
    return {
        "message": message.decode("ascii"),
        "r": f"{r:064x}",
        "s": f"{s:064x}",
    }

class BackupSignerRng:
    """A flawed device RNG: only the lower half changes after boot."""

    def __init__(self):
        self.boot_state = secrets.randbits(256 - LOW_BITS)

    def next_nonce(self) -> int:
        while True:
            nonce = (self.boot_state << LOW_BITS) | secrets.randbits(LOW_BITS)
            if 1 <= nonce < N:
                return nonce

def derive_key(private_key: int) -> bytes:
    material = private_key.to_bytes(32, "big")
    return hashlib.sha256(b"ITFest2026|Clockwork|" + material).digest()

def encrypt_flag(flag: bytes, private_key: int) -> dict[str, str]:
    key = derive_key(private_key)
    nonce = secrets.token_bytes(16)
    stream = bytearray()
    counter = 0
    while len(stream) < len(flag):
        stream.extend(hashlib.sha256(b"stream|" + key + nonce + counter.to_bytes(4, "big")).digest())
        counter += 1
    ciphertext = bytes(a ^ b for a, b in zip(flag, stream))
    tag = hmac.new(key, b"tag|" + nonce + ciphertext, hashlib.sha256).digest()[:16]
    return {"nonce": nonce.hex(), "ciphertext": ciphertext.hex(), "tag": tag.hex()}

def main() -> None:
    with open("flag.txt","rb") as f:
        FLAG = f.read().rstrip()

    private_key = secrets.randbelow(N - 1) + 1
    public_key = compress(scalar_mult(private_key, G))
    flawed_rng = BackupSignerRng()

    messages = [f"approve request {secrets.token_hex(8)}".encode("ascii") for _ in range(WEAK_SAMPLES + DECOY_SAMPLES)]
    samples = []
    for message in messages[:WEAK_SAMPLES]:
        sample = sign(message, private_key, flawed_rng.next_nonce())
        sample["ticket"] = secrets.token_hex(4)
        samples.append(sample)

    for message in messages[WEAK_SAMPLES:]:
        nonce = secrets.randbelow(N - 1) + 1
        sample = sign(message, private_key, nonce)
        sample["ticket"] = secrets.token_hex(4)
        samples.append(sample)

    secrets.SystemRandom().shuffle(samples)

    result = {
        "challenge": "Clockwork",
        "curve": "secp256k1",
        "public_key_compressed": public_key,
        "samples": samples,
        "encrypted_flag": encrypt_flag(FLAG, private_key),
    }
    json.dump(result, sys.stdout, indent=2)
    sys.stdout.write("\n")

if __name__ == "__main__":
    main()
