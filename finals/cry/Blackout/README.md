
# Blackout

## Author
`ji4xuu`

## Categories
Cryptography

## Description
"No AI? I think classic is hard enough."

## Hint
1. `prabsky69` just XORs and shifts, it is affine function which f(A ^ B) = f(A) ^ f(B) ^ f(0).
2. `2^40` is too much for bf. maybe split it and do MiTM will help? 
3. The equation is `f(secret_hi) ^ f(0) ^ tag = f(secret_lo)` and some script maybe :
```python
C = prabsky69(0, payload)
lookup = defaultdict(list)

# Phase 1: Meet
for s_hi in range(1 << 20):
    val = prabsky69(s_hi << 20, payload) ^ C ^ Tag
    lookup[val].append(s_hi << 20)

# Phase 2: Match
for s_lo in range(1 << 20):
    val = prabsky69(s_lo, payload)
    if val in lookup:
        for s_lo in range(1 << 20):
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

Terdapat dua varian solver yang disediakan (`solve.py` menggunakan *pure* Python RREF dan `solve.sage` menggunakan SageMath native GF(2)).
Inti penyelesaiannya: Manfaatkan fungsi `prabsky69` di `chall.py` sebagai *local oracle*. Jalankan fungsi dengan `secret = 0` untuk mengekstrak konstanta ($C$), lalu jalankan dengan bit tunggal (`1 << i`) yang di-XOR dengan $C$ untuk mengekstrak kolom-kolom matriks $40 \times 40$ ($A$). Selesaikan sistem persamaan linear $A \cdot k = Tag \oplus C$ untuk mendapatkan *secret*. Jika matriks *rank deficient* (< 40), kumpulkan sisa kandidat *secret* dari *null space* dan lakukan *bruteforce* ke server menggunakan token $\ge 10000$ kWh.

## Deployment Notes

* Server menjalankan `chall.py` (bisa dibungkus menggunakan `socat`, `xinetd`, atau `nsjail`).
* Pastikan *stdout* tidak ter-*buffer* (sudah ditangani via `sys.stdout.reconfigure(line_buffering=True)` di *source code*).

Keep private:

* `solve.py`
* `solve.sage`
