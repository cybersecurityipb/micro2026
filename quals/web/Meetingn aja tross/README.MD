# Shadow Office

**Kategori:** Web Exploitation

Northbridge Holdings baru saja merilis ulang portal karyawan internal
mereka. Sekilas tampilannya seperti aplikasi HR pada umumnya — ada login,
profil, pengumuman perusahaan, dan direktori karyawan. Terlihat seperti
aplikasi CRUD biasa.

Developer yang membangun ulang portal ini membuat API baru (v2). Frontend
hanya memanggil sebagian endpoint dari API tersebut. Masalahnya, versi
lama API (v1) yang seharusnya sudah pensiun... ternyata masih hidup.

Di suatu tempat di dalam sistem ini, CEO menyimpan sesuatu yang kamu cari.

Satu akun karyawan untuk memulai:

  ```
  Username : intern_alex
  Password : Welcome2026!
  ```
Author: Karyzrus


HINT

1. recon aja coba, baca bacain hal² administratif nya, bisa juga di root domain.
2. Frontend tidak memanggil semua endpoint yang tersedia di
   backend. Buka file JS nya coba, cek backend nya
3. Tu token penting banget bro, bisa decode aja coba. apa hayo yang benar benar dicek server?
4. Penamaan "v2" menyiratkan pernah ada "v1". bisa aja endpoint v1 masi ada loh

