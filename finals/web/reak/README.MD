# Healthy Bon

**Kategori:** Web · **Difficulty:** Easy–Medium · **Flag:** `ITFest26{...}`

Panel audit gizi internal ada di `/admin`, katanya khusus staf terautentikasi.
Buktikan sebaliknya dan ambil flag-nya.

**Des:**
Yah ini pemula reak 

**Author**
Syalim

**Flag:**

```ITFest26{g4nt3ng_b4ng36_y4n3_s0lv3_chl_gu3_s3l4m4ty4444_<team-hash>}```

**Hint:**

1. Coba anuin path
2. Kulik inisial tengah
3. dia berlapis sih
4. /ts/ts/ts


## Deploy

```bash
cp .env.example .env
# isi FLAG dan ADMIN_TOKEN di .env
docker compose up --build
```

App berjalan di `http://localhost:3000`.

- `/`      publik
- `/admin` diproteksi middleware (redirect ke `/` jika tidak terautentikasi)

Flag disimpan di server (env `FLAG`) dan tidak pernah dikirim ke browser kecuali
`/admin` berhasil dibuka. `.env` di-gitignore, jadi flag tidak ikut ter-publish.

## Catatan author

`solver/` dan `SOLVE.md` berisi bocoran solusi. Jaga repo tetap privat sampai
CTF selesai, atau hapus keduanya untuk handout peserta.
