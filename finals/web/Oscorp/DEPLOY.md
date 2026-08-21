# OSCORP Intranet — Organizer Notes

> **Bukan untuk peserta.** `README.md` adalah deskripsi soal (participant-facing).
> File ini berisi catatan teknis untuk panitia.

Web exploitation challenge: **JWT — weak HMAC secret** (`greengoblin`, ada di
rockyou.txt) → privilege escalation `intern` → `admin`. Peserta bisa register &
CRUD project riset; flag disimpan di dalam project **approved** ("Project
GOBLIN") yang cuma bisa dibuka admin.

- **Category:** Web Exploitation
- **Difficulty:** Easy–Medium (~30 min)
- **Distribution:** Blackbox — peserta hanya dapat URL, **tanpa source**.

## Layout

```
Oscorp/
├── README.md              # deskripsi soal (participant-facing)
├── DEPLOY.md              # catatan panitia (file ini)
├── server.js              # Express + jsonwebtoken + node:sqlite
├── package.json
├── Dockerfile             # node:24-alpine, non-root user
├── docker-compose.yml     # GZCTF_FLAG, read_only, tmpfs /tmp, healthcheck
├── .dockerignore
├── .gitignore
└── solver/                # solve.py + writeup.md + README.md
```

## Flag

Flag di-inject lewat env **`GZCTF_FLAG`** (konvensi platform GZCTF). Saat start,
`server.js` men-seed project approved dengan flag tsb lalu menghapusnya dari env.
Untuk local testing, `docker-compose.yml` sudah set
`GZCTF_FLAG: "ITFest26{local_dynamic_flag}"`; di GZCTF, platform akan meng-override
dengan flag dinamis per tim.

## Run lokal (sebagai panitia)

```bash
docker compose up --build
# open http://localhost:8086
# register akun sendiri di halaman login
```

SQLite dibuat & di-seed saat start pertama (admin `norman.osborn` + approved
"Project GOBLIN" berisi flag).

## Deploy

- **GZCTF:** cukup build image & set `GZCTF_FLAG`. Port internal container = 8080.
- **VPS standalone:** `docker compose up --build -d` (edit `GZCTF_FLAG` di
  `docker-compose.yml` untuk flag statis).

**Penting:** `JWT_SECRET` harus tetap `greengoblin` (itu inti vulnerability).
Jangan diperkuat.

> ⚠️ **Jangan commit `rockyou.txt`.** Itu alat milik peserta (Kali
> `/usr/share/wordlists/`, SecLists, dll), bukan bagian challenge. Sudah
> di-`.gitignore`.

## Intended solution (ringkas)

1. Register → JWT `token` cookie (`alg: HS256`, `"role":"intern"`).
2. Dashboard punya section "Approved Projects" berisi "Project GOBLIN". Buka
   (`/projects/1`) → **403** "only admin may open it".
3. Crack secret JWT dengan rockyou.txt (`hashcat -m 16500`,
   `john --format=HMAC-SHA256`, atau `jwt_tool -C`) → `greengoblin`.
4. Re-sign token dengan `"role":"admin"`, replay ke approved project → flag.

Detail lengkap: `solver/writeup.md`. Terverifikasi via `solver/solve.py`.

## Notes

- `jwt.verify` di-pin ke `algorithms: ["HS256"]`, jadi `alg:none` & RS↔HS
  confusion tertutup — satu-satunya jalan adalah crack secret.
- Register selalu bikin akun `intern`; tidak ada cara register sebagai admin.
  Admin seed (`norman.osborn`) pakai password random yang tidak diketahui.
- Token expire 1 jam (cukup lega untuk solve 30 menit).
- SQLite (`node:sqlite`, bawaan Node 24) menyimpan users & projects; DB ditaruh
  di `/tmp` (tmpfs) supaya kompatibel dengan `read_only: true`.
