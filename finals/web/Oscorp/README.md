# OSCORP INTRANET

**Kategori:** Web Exploitation

Jadi temenku ini researcher di Oscorp Industries, dia tuh orangnya penasaran
banget. Dia dari tadi udah aku bilangin tapi masih BATU banget, dia masih kekeh
buat coba akses secret projectnya. Emangnya dengan dia BATU begitu, bisa liat
secret projectnya?

**Notes:** *Batu* — dalam bahasa gaul, "batu" berarti keras kepala, susah
diatur, atau tidak mau mendengarkan nasihat orang lain.

Daftar akun sendiri untuk memulai.



**Author:** rafidtya

---

### HINT

1. daftar dulu, keliling portalnya — coba semua fitur yang bisa diakses seorang
   intern.
2. pas login, perhatiin cookie/token yang dikasih server. bentuknya kayak JWT
   (tiga bagian dipisah titik, base64). decode dulu isinya.
3. ada konten yang "cuma buat admin". biar bisa buka, kamu harus bisa
   nandatangani ulang tokennya — artinya kamu butuh *secret* yang dipakai server.
4. secret-nya bukan random — itu kata yang umum. coba gebuk pakai wordlist
   paling terkenal itu (yang namanya dari **batu**). mode hashcat buat JWT
   = `16500`.
