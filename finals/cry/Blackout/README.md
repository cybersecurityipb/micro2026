
# Blackout

## Author
`ji4xuu`

## Categories
Cryptography

## Description
Smart Meter v2.1 PT Prabsky diklaim tamper-proof. Forge token >= 10.000 kWh dan nyalakan datacenter.

"No AI? I think classic is hard enough."

## Hint
1. Isn't `prabsky69` just XORs and shifts?
2. Classic local oracle. Have you tried `secret = 0`?
3. It's an affine function over GF(2). `Tag = A * k ⊕ C`.
4. Gaussian elimination. Matrix rank < 40? *Null space* is your friend.

## Flag
```text
ITFest26{pray_for_ntt_m3t3r4n_l1str1k_b0b0l_v1a_gf2_m4tr1x_9921}

```

## Attachments

* `chall.py`

## Connection

```bash
  nc <host> 1337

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
