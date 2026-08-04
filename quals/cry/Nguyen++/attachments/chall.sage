import os
import json
from Crypto.Util.number import bytes_to_long, getPrime


def point_sum(points, zero):
    acc = zero
    for point in points:
        acc += point
    return acc


p = getPrime(384)
q = getPrime(384)
n = p * q

Gx = bytes_to_long(os.urandom(32))
Gy = bytes_to_long(os.urandom(32))
a = randint(1, n**2)
b = (Gy**2 - (Gx**3 + a * Gx)) % (n**2)

E_n = EllipticCurve(Zmod(n), [a, b])
gift = int(E_n.change_ring(GF(p)).order() * E_n.change_ring(GF(q)).order())
assert gift * E_n(Gx, Gy) == E_n(0, 1, 0)

E = EllipticCurve(Zmod(n**2), [a, b])
base = E(Gx, Gy)
hidden = [randint(1, n) * base for _ in range(16)]
coeff_rows = [list(os.urandom(16)) for _ in range(64)]

coeff_cols = list(zip(*coeff_rows))
assert len(set(coeff_cols)) == 16
ordered = sorted(zip(coeff_cols, hidden), key=lambda x: x[0])
coeff_cols = [col for col, point in ordered]
hidden = [point for col, point in ordered]
coeff_rows = [list(row) for row in zip(*coeff_cols)]

points = [
    point_sum([coef * point for coef, point in zip(row, hidden)], E(0, 1, 0))
    for row in coeff_rows
]

target_coeffs = [3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59]
target = point_sum(
    [coef * point for coef, point in zip(target_coeffs, hidden)],
    E(0, 1, 0),
)

instance = {
    "gift": str(gift),
    "points": [[str(int(x)), str(int(y))] for x, y in [P.xy() for P in points]],
    "target_coeffs": [int(x) for x in target_coeffs],
    "target_x": str(int(target.xy()[0])),
}

with open("instance.json", "w") as f:
    json.dump(instance, f, indent=2)
    f.write("\n")

print("[+] wrote instance.json")
