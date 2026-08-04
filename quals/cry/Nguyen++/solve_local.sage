#!/usr/bin/env sage
import ast
import hashlib
import os
from itertools import combinations, product
from math import isqrt

os.environ.setdefault("PWNLIB_NOTERM", "1")
os.environ.setdefault("TERM", "dumb")

from pwn import *
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad
from Crypto.Util.number import long_to_bytes


def bytes_to_long(data):
    return int.from_bytes(data, "big")


def make_smooth_order_prime():
    while True:
        p = 2
        while p.nbits() < 240:
            p *= random_prime(10**6)
        p += 1
        if is_prime(p):
            return p


def make_magic_prime(magic):
    while True:
        smooth_prime = make_smooth_order_prime()
        p = ((magic << 248) // (smooth_prime - 1) + 1) * (smooth_prime - 1) + 1
        if p >> 248 != magic:
            continue
        if not is_prime(p):
            continue
        if list(factor(p - 1))[-1][0].nbits() >= 46:
            continue
        return p


def make_magic_data_and_exponent(p):
    g = Integer(GF(p).multiplicative_generator())
    while True:
        r = randint(1, 2^128)
        if gcd(r, p - 1) != 1:
            continue

        data = power_mod(g, r, p)
        h = bytes_to_long(hashlib.sha384(long_to_bytes(int(data))).digest())
        if h == 0 or h >= p:
            continue

        e = discrete_log(Mod(h, p), Mod(data, p))
        return int(data), int(e)


def unlock_full_point_archive(io):
    io.sendlineafter(b"> ", b"3")
    io.recvuntil(b"Magic: ")
    magic = Integer(io.recvline().strip().decode(), 16)

    print("[*] solving magic rsa")
    p = make_magic_prime(magic)
    data, e = make_magic_data_and_exponent(p)

    io.sendlineafter(b"N:> ", str(p).encode())
    io.sendlineafter(b"E:> ", str(e).encode())
    io.sendlineafter(b"data:> ", long_to_bytes(data).hex().encode())
    io.recvuntil(b"archive unlocked")


def collect_service_output():
    here = os.path.dirname(os.path.abspath(__file__))
    env = os.environ.copy()
    env["INSTANCE_PATH"] = "private/instance.json"
    io = process(["python3", "service.py"], cwd=here, env=env, level="debug")

    io.sendlineafter(b"> ", b"1")
    io.recvuntil(b"gift = ")
    gift = int(io.recvline().strip())

    unlock_full_point_archive(io)

    io.sendlineafter(b"> ", b"4")
    io.recvuntil(b"points = ")
    points = ast.literal_eval(io.recvline().decode())

    io.sendlineafter(b"> ", b"5")
    io.recvuntil(b"target_coeffs = ")
    target_coeffs = ast.literal_eval(io.recvline().decode())
    io.recvuntil(b"flagct = ")
    flagct = ast.literal_eval(io.recvline().decode())

    io.sendlineafter(b"> ", b"6")
    io.close()
    return {
        "gift": gift,
        "points": points,
        "target_coeffs": target_coeffs,
        "flagct": flagct,
    }


def point_add(P, Q, a, n2):
    X1, Y1, Z1 = P
    X2, Y2, Z2 = Q
    if (X1, Y1, Z1) == (0, 1, 0):
        return Q
    if (X2, Y2, Z2) == (0, 1, 0):
        return P

    U1, U2 = (Y2 * Z1) % n2, (Y1 * Z2) % n2
    V1, V2 = (X2 * Z1) % n2, (X1 * Z2) % n2
    if V1 == V2:
        if U1 == U2:
            return point_dbl(P, a, n2)
        return (0, 1, 0)

    u, v, w = (U1 - U2) % n2, (V1 - V2) % n2, (Z1 * Z2) % n2
    v2 = (v * v) % n2
    v3 = (v2 * v) % n2
    V2v2 = (V2 * v2) % n2
    A = (u * u * w - v3 - 2 * V2v2) % n2
    X3 = (v * A) % n2
    Y3 = (u * (V2v2 - A) - v3 * U2) % n2
    Z3 = (v3 * w) % n2
    return (X3, Y3, Z3)


def point_dbl(P, a, n2):
    X1, Y1, Z1 = P
    if (X1, Y1, Z1) == (0, 1, 0):
        return P

    X1sq = (X1 * X1) % n2
    Z1sq = (Z1 * Z1) % n2
    w = (3 * X1sq + a * Z1sq) % n2
    s = (Y1 * Z1) % n2
    s2 = (s * s) % n2
    s3 = (s2 * s) % n2
    B = (X1 * Y1 * s) % n2
    h = (w * w - 8 * B) % n2
    X3 = (2 * h * s) % n2
    Y3 = (w * (4 * B - h) - 8 * Y1 * Y1 * s2) % n2
    Z3 = (8 * s3) % n2
    return (X3, Y3, Z3)


def point_mul(k, P, a, n2):
    R = (0, 1, 0)
    T = P
    while k > 0:
        if k & 1:
            R = point_add(R, T, a, n2)
        T = point_dbl(T, a, n2)
        k >>= 1
    return R


def recover_curve_parameters(points):
    E_vals = [ZZ(y)^2 - ZZ(x)^3 for x, y in points]
    diff_E = [E_vals[i] - E_vals[0] for i in range(1, 20)]
    diff_X = [ZZ(points[i][0]) - ZZ(points[0][0]) for i in range(1, 20)]

    modulus_relations = []
    for i in range(18):
        relation = diff_E[i] * diff_X[i + 1] - diff_E[i + 1] * diff_X[i]
        modulus_relations.append(relation)

    n2 = abs(ZZ(gcd(modulus_relations)))
    n = ZZ(isqrt(int(n2)))
    assert n^2 == n2

    a = 0
    for de, dx in zip(diff_E, diff_X):
        if gcd(dx, n2) == 1:
            a = (de * inverse_mod(dx, n2)) % n2
            break

    b = (E_vals[0] - a * points[0][0]) % n2
    return n2, n, a, b


def extract_padic_logs(gift, points, n2, n, a):
    logs = []
    for x, y in points:
        QX, QY, QZ = point_mul(int(gift), (int(x), int(y), 1), int(a), int(n2))
        t = (QX * inverse_mod(QY, n2)) % n2
        logs.append(ZZ(t // n))
    return logs


def recover_byte_rows(logs, n):
    B = matrix(ZZ, logs).T.augment(matrix.identity(64)).stack(vector([n] + [0] * 64))
    relations = B.LLL()[:48, 1:]

    R = relations.T.augment(matrix.identity(64))
    R[:, :48] *= n
    R = R.LLL()

    short_relations = []
    for row in R:
        if any(x != 0 for x in row[:48]):
            continue
        short_relations.append(row[48:])

    byte_rows = []
    seen = set()
    for r in range(1, 6):
        for picked in combinations(short_relations, r):
            for signs in product((-1, 1), repeat=r):
                row = sum(sgn * vec for sgn, vec in zip(signs, picked))
                if all(0 <= x < 256 for x in row):
                    row_key = tuple(map(int, row))
                    if row_key not in seen:
                        seen.add(row_key)
                        byte_rows.append(vector(ZZ, row_key))

    byte_rows = sorted(byte_rows, key=lambda row: tuple(map(int, row)))
    assert len(byte_rows) == 16, len(byte_rows)
    return byte_rows


def solve_point_combination(public_points, byte_rows, target_coeffs):
    A = matrix(ZZ, list(byte_rows)).T
    D_snf, U, V = A.smith_form()
    target = vector(ZZ, target_coeffs) * V

    snf_solution = vector(ZZ, 64)
    for i in range(16):
        assert target[i] % D_snf[i, i] == 0
        snf_solution[i] = target[i] // D_snf[i, i]

    point_weights = snf_solution * U

    target_point = public_points[0] - public_points[0]
    for i in range(64):
        coeff = int(point_weights[i])
        if coeff > 0:
            target_point += coeff * public_points[i]
        elif coeff < 0:
            target_point -= (-coeff) * public_points[i]
    return target_point


def decrypt_flag(flagct, target_point):
    key = hashlib.sha256(str(target_point.xy()[0]).encode()).digest()[:16]
    cipher = AES.new(key, AES.MODE_CBC, b"\0" * 16)
    return unpad(cipher.decrypt(flagct), 16)


print("[*] collecting data from service")
service_output = collect_service_output()
gift = service_output["gift"]
points = service_output["points"]
target_coeffs = service_output["target_coeffs"]
flagct = service_output["flagct"]
print("[+] got service output")

print("[*] recovering n^2, n, a, b")
n2, n, a, b = recover_curve_parameters(points)
print(f"[+] n = {n}")

E = EllipticCurve(Zmod(n2), [a, b])
public_points = [E(x, y) for x, y in points]

print("[*] extracting p-adic logs")
logs = extract_padic_logs(gift, points, n2, n, a)

print("[*] recovering byte rows with LLL")
byte_rows = recover_byte_rows(logs, n)
print("[+] recovered byte rows")

print("[*] solving integer row combination")
target_point = solve_point_combination(public_points, byte_rows, target_coeffs)

print("[*] decrypting flag")
flag = decrypt_flag(flagct, target_point)

print("[+] flag:")
print(flag.decode())
