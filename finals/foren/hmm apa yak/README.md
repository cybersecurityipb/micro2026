# hmm apa yak

## Author : 
`asburg`

---

aduh ini prosesnya ngapain yak

---

## Files Provided

| File | Description | SHA256 Hash |
| :--- | :--- | :--- |
| [`chall.DMP`](./chall.DMP) | Windows Dump File | 3933d1d362b4860a218f0645ec7fd84ca3b0a2ab4943ee82e0ef03876194b322 |

---

## Hint 

**Hint 1:** Kata bang dur ini tuh prosesnya ngambil paket

**Hint 2:** Kata bang dur ini paketnya isinya ada sesuatu kayak crypto gitu

**Hint 3:** Kata bang dur ini coba ambil 1 byte setelah penandanya lalu gabungin deh

**Hint 4:** Kata bang dur pake bulk extractor aja

---

## Flag

`ITFest2026{iyak_sekian_dari_foren_itfest_karena_sekarang_kita_udah_ada_goat_pwn_v8}`

---


## Solve Path

`Bulk Extractor DMP` > `Analysis PCAP` > `Ambil data per paket lalu gabungin` > `XOR cipher dan key` > `Dapet Flag`
