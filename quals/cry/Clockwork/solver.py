#!/usr/bin/env python3

import hashlib
import hmac
import itertools
import json
import sys
from fractions import Fraction
from pathlib import Path

P = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
G = (
    0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
    0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8,
)

LOW_BITS = 128
BOUND = 1 << LOW_BITS
SUBSET_SIZE = 4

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

def scalar_mult(value, point=G):
    result = None
    addend = point
    while value:
        if value & 1:
            result = point_add(result, addend)
        addend = point_add(addend, addend)
        value >>= 1
    return result

def compress(point):
    x, y = point
    prefix = "02" if y % 2 == 0 else "03"
    return prefix + f"{x:064x}"

def nearest_integer(value: Fraction) -> int:
    floor = value.numerator // value.denominator
    remainder = value - floor
    if remainder > Fraction(1, 2):
        return floor + 1
    if remainder < Fraction(-1, 2):
        return floor - 1
    return floor

def gram_schmidt(basis):
    count = len(basis)
    dimension = len(basis[0])
    orthogonal = []
    mu = [[Fraction(0) for _ in range(count)] for _ in range(count)]
    norms = []

    for i in range(count):
        vector = [Fraction(value) for value in basis[i]]
        for j in range(i):
            dot = sum(Fraction(basis[i][k]) * orthogonal[j][k] for k in range(dimension))
            mu[i][j] = dot / norms[j]
            vector = [vector[k] - mu[i][j] * orthogonal[j][k] for k in range(dimension)]
        orthogonal.append(vector)
        norms.append(sum(value * value for value in vector))
    return mu, norms

def lll_reduce(basis, delta=Fraction(3, 4)):
    basis = [list(map(int, row)) for row in basis]
    k = 1
    mu, norms = gram_schmidt(basis)

    while k < len(basis):
        for j in range(k - 1, -1, -1):
            coefficient = nearest_integer(mu[k][j])
            if coefficient:
                basis[k] = [x - coefficient * y for x, y in zip(basis[k], basis[j])]
                mu, norms = gram_schmidt(basis)

        if norms[k] >= (delta - mu[k][k - 1] ** 2) * norms[k - 1]:
            k += 1
        else:
            basis[k], basis[k - 1] = basis[k - 1], basis[k]
            mu, norms = gram_schmidt(basis)
            k = max(k - 1, 1)
    return basis

def signed_mod(value: int, modulus: int) -> int:
    value %= modulus
    return value - modulus if value > modulus // 2 else value

def prepare(sample):
    message_hash = int.from_bytes(hashlib.sha256(sample["message"].encode("ascii")).digest(), "big")
    r = int(sample["r"], 16)
    s = int(sample["s"], 16)
    inverse_s = pow(s, -1, N)
    # k_i = a_i + t_i*d (mod N)
    return (message_hash * inverse_s) % N, (r * inverse_s) % N

def build_lattice(subset):
    prepared = [prepare(sample) for sample in subset]
    reference_a, reference_t = prepared[-1]
    a_values = [(a - reference_a) % N for a, _ in prepared[:-1]]
    t_values = [(t - reference_t) % N for _, t in prepared[:-1]]
    count = len(t_values)

    basis = []
    for index in range(count):
        row = [0] * (count + 2)
        row[index] = N * N
        basis.append(row)
    basis.append([N * value for value in t_values] + [BOUND, 0])
    basis.append([N * value for value in a_values] + [0, N * BOUND])
    return basis, a_values, t_values

def vector_combinations(reduced_basis):
    for row in reduced_basis:
        yield row

    for coefficients in itertools.product(range(-2, 3), repeat=len(reduced_basis)):
        if not any(coefficients):
            continue
        yield [
            sum(coefficient * row[column] for coefficient, row in zip(coefficients, reduced_basis))
            for column in range(len(reduced_basis[0]))
        ]

def recover_private_key(samples, expected_public_key):
    for subset_numbers in itertools.combinations(range(len(samples)), SUBSET_SIZE):
        subset = [samples[index] for index in subset_numbers]
        basis, a_values, t_values = build_lattice(subset)
        reduced = lll_reduce(basis)

        for vector in vector_combinations(reduced):
            if abs(vector[-1]) != N * BOUND or vector[-2] % BOUND != 0:
                continue

            sign = vector[-1] // (N * BOUND)
            candidate = (sign * (vector[-2] // BOUND)) % N
            if candidate == 0:
                continue

            residuals = [signed_mod(t * candidate + a, N) for a, t in zip(a_values, t_values)]
            if not all(abs(value) < BOUND for value in residuals):
                continue
            if compress(scalar_mult(candidate)) == expected_public_key:
                return candidate, subset_numbers
    raise RuntimeError("private key not recovered; check LOW_BITS and the instance")

def derive_key(private_key):
    return hashlib.sha256(b"ITFest2026|Clockwork|" + private_key.to_bytes(32, "big")).digest()

def decrypt_flag(encrypted, private_key):
    key = derive_key(private_key)
    nonce = bytes.fromhex(encrypted["nonce"])
    ciphertext = bytes.fromhex(encrypted["ciphertext"])
    supplied_tag = bytes.fromhex(encrypted["tag"])
    expected_tag = hmac.new(key, b"tag|" + nonce + ciphertext, hashlib.sha256).digest()[:16]
    if not hmac.compare_digest(supplied_tag, expected_tag):
        raise RuntimeError("authentication failed")

    stream = bytearray()
    counter = 0
    while len(stream) < len(ciphertext):
        stream.extend(hashlib.sha256(b"stream|" + key + nonce + counter.to_bytes(4, "big")).digest())
        counter += 1
    return bytes(a ^ b for a, b in zip(ciphertext, stream)).decode("utf-8")


def main(): 
    if len(sys.argv) != 2:
        raise SystemExit(f"usage: {Path(sys.argv[0]).name} output.json")
    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    private_key, subset = recover_private_key(data["samples"], data["public_key_compressed"])
    flag = decrypt_flag(data["encrypted_flag"], private_key)
    print(f"[+] vulnerable sample indexes: {', '.join(map(str, subset))}")
    print(f"[+] private key: 0x{private_key:064x}")
    print(f"[+] flag: {flag}")


if __name__ == "__main__":
    main()
