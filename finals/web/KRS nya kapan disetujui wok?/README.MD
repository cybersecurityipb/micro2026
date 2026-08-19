# KRS nya kapan disetujui wok?

**Kategori:** Web Exploitation

## Author
Karyzrus

## Categories
Web Exploitation

## Description
Kampus raja ngawi baru saja membuka periode pengisian KRS mereka. Beberapa
mata kuliah memiliki prasyarat dan kuota terbatas. Katanya, semua aturan
sudah diterapkan di sistem, coba buktikan sendiri.

**Format flag:** `ITFest26{...}`

Login akun nya:
NIM: `23140010` 
Password: `Mahasiswa#2026` 

## Hint

**Hint 1:** Lihat request apa saja yang terjadi saat membuka detail mata
kuliah dan menekan "Ambil Kelas".

**Hint 2:** Ada endpoint yang memvalidasi kelayakan sebelum enroll,
apa sebenarnya yang diikat oleh hasil validasi itu?

**Hint 3:** Kamu eligible untuk satu mata kuliah. bukti
eligible itu dipakai untuk mata kuliah lain loh,


## Flag
```
ITFest26{Nguwawor_loh_cik_bukannya_kuliah_malah_unjuk_kebolehan}
