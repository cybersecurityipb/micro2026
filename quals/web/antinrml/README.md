# ANTINRML

**Kategori:** Web Exploitation

ANTINRML adalah pasar beat hipdut bawah tanah — tempat producer ketemu pembeli.
Sekilas tampilannya kayak toko online biasa: ada login, katalog beat, keranjang,
riwayat pembelian, dan profil. Kelihatan seperti aplikasi CRUD e-commerce standar.

Kamu bantuin seorang rapper *upcoming* dari Citayem yang lagi seret duit. Dia
pengen banget si **SECRET BEATS — ANTINRML Exclusive**, tapi harganya jauh di atas
saldo yang dia punya.

Di suatu tempat di dalam sistem ini, master dari beat eksklusif itu disimpan.
Ambil.

Daftar akun sendiri untuk memulai



**Author:** UTARA

---

### HINT

1. recon aja dulu — keliling toko-nya, cobain semua fitur (katalog, cart,
   checkout, profil, history). baca-bacain yang keliatan administratif.
2. frontend nggak manggil semua endpoint yang ada di backend. buka file JS-nya
   coba (walau keliatan berantakan), cek apa aja yang dikirim ke backend pas
   kamu klik-klik.
3. yang keliatan "cuma buat admin" itu... yakin jalannya ke situ? kadang yang
   paling ngajakin malah buntu.
4. sebenernya siapa sih yang ngitung harga sama bikin kode diskonnya? server
   beneran ngecek, apa percaya gitu aja sama apa yang dikirim frontend?
