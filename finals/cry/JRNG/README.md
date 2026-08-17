# JRNG

## Author

`ji4xuu`

## Categories

Cryptography

## Description

Ji4xuu Random Number Generator.

## Hint

1. Gather four diff eq, give multiples of $p$.
2. Gather three diff eq, give $k$.
3. Suppose state + $k$ = $Z_k$, how is it?
4. Remember something about FLT?

## Flag

```text
ITFest26{pr0bs3t_k3n4_p0st_kkn_syndr0m3_m4l3s_kuly4h}

```

## Attachments

* `chall.py`

## Connection

```bash
  nc <host> 1338

```

## Solution

Inti penyelesaiannya bergantung pada manipulasi aljabar dan Teori Bilangan untuk membongkar parameter generator tanpa melakukan *bruteforce*.

1. **Recover Hidden Modulus ($p$):** Lakukan 4 kali *query* ke Oracle dengan input $x = 0, 1, 2, 3$. Susun 4 persamaan selisih (atau hitung *3rd finite difference*) dari hasil yang didapat. Eliminasi variabel untuk mendapatkan hasil $V$ di mana $V - 6$ adalah kelipatan dari $p$ ($c \cdot p$). Lakukan faktorisasi untuk mengekstrak bilangan prima $p$.
2. **Recover Shift ($k$):** Setelah $p$ didapatkan, gunakan 3 persamaan awal dalam operasi modulo $p$. Lakukan eliminasi (atau *2nd finite difference*) untuk menyisakan dan mengekstrak nilai konstanta $k$.
3. **State Substitution:** Analisis koefisien polinomial untuk menyadari bahwa $f(x) = (x+k)^3 - k \pmod p$. Jika kita mendefinisikan $Z_n = S_n + k$, maka transisi *state* mesin tersebut disederhanakan menjadi $Z_{n+1} = Z_n^3 \pmod p$.
4. **Time Travel (FLT):** Karena mesin berputar 1337 kali, persamaan akhirnya adalah $Z_{1337} = Z_0^{3^{1337}} \pmod p$. Gunakan Teorema Kecil Fermat (Fermat's Little Theorem) untuk menghitung invers eksponen $D \equiv (3^{1337})^{-1} \pmod{p-1}$. Pangkatkan state terakhir yang sudah ditambah $k$ dengan $D$ modulo $p$ untuk memulihkan $Z_0$. Kurangi dengan $k$ untuk mendapatkan *Genesis Seed* ($S_0$).

## Deployment Notes

* Server menjalankan `chall.py` (bisa dibungkus menggunakan `socat`, `xinetd`, atau `nsjail`).
* Pastikan *stdout* tidak ter-*buffer* (sudah ditangani via `sys.stdout.reconfigure(line_buffering=True)` di *source code*).

Keep private:

* `solve.py`
