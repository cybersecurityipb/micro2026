
# Blackout

## Author
`ji4xuu`

## Categories
Cryptography

## Description
"No AI? I think classic is hard enough."

## Hint
1. `prabsky69` just XORs and shifts, it is an affine function where `f(A ^ B) = f(A) ^ f(B) ^ f(0)`.
2. `2^40` is too much for bf. Maybe split it and do MitM will help?
3. The equation is `f(secret_hi) ^ f(0) ^ tag = f(secret_lo)` and some script maybe:
```python
from collections import defaultdict
C = prabsky69(0, payload)
lookup = defaultdict(list)
candidates = []

# Phase 1: Meet
for s_hi in range(1 << 20):
    val = prabsky69(s_hi << 20, payload) ^ C ^ tag
    lookup[val].append(s_hi << 20)

# Phase 2: Match
for s_lo in range(1 << 20):
    val = prabsky69(s_lo, payload)
    if val in lookup:
        for s_hi_shifted in lookup[val]:
            candidates.append(s_hi_shifted | s_lo)

```

4. The solution probably not just 1, but the valid is just one.

## Flag

```text
ITFest26{pray_for_ntt_m3t3r4n_l1str1k_b0b0l_v1a_gf2_m4tr1x_9921}

```

## Attachments

* `chall.py`

## Connection

```bash
  nc <host> 6000

```

## Solution

Terdapat dua pendekatan penyelesaian yang disediakan melalui 3 varian *solver*:

**1. Meet-in-the-Middle (MitM) - `solve_bf.py`**
Pendekatan algoritmik murni. Memanfaatkan sifat linier (Affine) dari fungsi generator token `prabsky69`. Karena $2^{40}$ terlalu lambat untuk *bruteforce* murni, *secret* dibelah menjadi dua bagian 20-bit ($S_{hi}$ dan $S_{lo}$).

* Lakukan iterasi $2^{20}$ untuk menghitung ruas kiri: $F(S_{hi}) \oplus F(0) \oplus Tag$, dan simpan hasilnya ke dalam *Hash Map* / *Dictionary*.
* Lakukan iterasi $2^{20}$ untuk ruas kanan $F(S_{lo})$ dan cari kecocokannya di dalam *Dictionary*.
* Karena efek *rank-deficient*, gabungan ini akan menghasilkan banyak kandidat *secret*. Kumpulkan semuanya dan lakukan *bruteforce* otomatis ke server menggunakan token $\ge 10000$ kWh hingga *flag* didapatkan.

**2. GF(2) Matrix / Gaussian Elimination - `solve_math.py` & `solve_math.sage`**
Pendekatan aljabar linier. Manfaatkan fungsi `prabsky69` sebagai *local oracle*. Jalankan fungsi dengan `secret = 0` untuk mengekstrak konstanta ($C$), lalu jalankan dengan bit tunggal (`1 << i`) yang di-XOR dengan $C$ untuk mengekstrak kolom-kolom matriks $40 \times 40$ ($A$). Selesaikan sistem persamaan linear $A \cdot k = Tag \oplus C$ untuk mendapatkan *secret* secara instan.

## Deployment Notes

* Server menjalankan `chall.py` (bisa dibungkus menggunakan `socat`, `xinetd`, atau `nsjail`).
* Pastikan *stdout* tidak ter-*buffer* (sudah ditangani via `sys.stdout.reconfigure(line_buffering=True)` di *source code*).

Keep private:

* `solve_bf.py`
* `solve_math.py`
* `solve_math.sage`

