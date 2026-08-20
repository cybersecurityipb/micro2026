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

**Hint 1:** Coba klik "Ambil Kelas" di mata kuliah yang belum kamu penuhi prasyaratnya. Perhatikan semua request yang terjadi, bukan cuma yang gagal.

**Hint 2:** Cari request ke `POST /api/krs/validate`. Perhatikan field apa saja yang ada di response-nya.

**Hint 3:** `validation_id` cuma token acak, dia tidak menyimpan informasi "untuk mata kuliah yang mana" di dalam requestnya sendiri.

**Hint 4:** Ambil `validation_id` dari mata kuliah yang kamu eligible, lalu pakai token itu saat enroll ke mata kuliah lain.

## Flag
```
ITFest26{Nguwawor_loh_cik_bukannya_kuliah_malah_unjuk_kebolehan}
