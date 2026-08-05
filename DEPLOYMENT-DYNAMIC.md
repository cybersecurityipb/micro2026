# Deployment challenge dinamis micro2026 ke GZCTF + K3s

Dokumen ini khusus untuk arsitektur ITFest saat ini: GZCTF berjalan dengan
Docker di VPS Web, sedangkan container challenge dibuat oleh K3s di VPS
Challenge. File Compose di tiap challenge hanya untuk smoke test lokal; GZCTF
tidak menjalankan Compose tersebut.

## Status audit

| Challenge | Mode GZCTF | Port | Status |
| --- | --- | ---: | --- |
| Nguyen++ | Dynamic Container | 5000/TCP | Siap setelah patch deployment |
| broken | Dynamic Container | 1337/TCP | Siap setelah patch deployment; QEMU paling berat |
| kopdes | Dynamic Container | 9999/TCP | Siap setelah patch deployment |
| oktagram | Dynamic Container | 1337/TCP | Siap setelah patch deployment |
| Clockwork | Static Attachment | - | Generator offline; belum menjadi service dinamis |
| prime era | - | - | Belum siap: README belum selesai dan fungsi Python hilang |
| Tampilan Bang Durr | - | - | Belum siap: hanya frontend; API backend tidak ada |

Semua image challenge di atas adalah `linux/amd64`. Pastikan VPS Challenge
menampilkan `x86_64`:

```bash
uname -m
```

## 1. Publish image ke GHCR

Workflow `.github/workflows/publish-dynamic-images.yml` akan membangun empat
image ketika perubahan masuk ke branch `main`, atau ketika dijalankan manual
dari tab **Actions**. Hasilnya:

```text
ghcr.io/cybersecurityipb/micro2026-nguyenpp:latest
ghcr.io/cybersecurityipb/micro2026-broken:latest
ghcr.io/cybersecurityipb/micro2026-kopdes:latest
ghcr.io/cybersecurityipb/micro2026-oktagram:latest
```

Untuk event produksi, sebaiknya gunakan tag `sha-<commit penuh>` yang dihasilkan
workflow, bukan `latest`, agar image tidak berubah saat kompetisi berjalan.

Jika package GHCR dibuat public, K3s bisa menarik image tanpa credential. Jika
package tetap private, buat PAT GitHub khusus dengan izin `read:packages`, lalu
di VPS Challenge buat konfigurasi berikut:

```bash
install -d -m 0755 /etc/rancher/k3s
install -m 0600 /dev/null /etc/rancher/k3s/registries.yaml
nano /etc/rancher/k3s/registries.yaml
```

Isi:

```yaml
mirrors:
  "ghcr.io":
    endpoint:
      - "https://ghcr.io"
configs:
  "ghcr.io":
    auth:
      username: GITHUB_USERNAME
      password: GHCR_PAT_READ_PACKAGES
```

Terapkan dan uji pull:

```bash
systemctl restart k3s
systemctl --no-pager --full status k3s
k3s crictl pull ghcr.io/cybersecurityipb/micro2026-kopdes:latest
```

Jangan commit PAT ke repository atau menempelkannya ke konfigurasi challenge.

## 2. Buka NodePort challenge

Endpoint raw TCP tidak memakai HTTPS. Pemain akan mengakses hostname challenge
dengan port acak, misalnya `nc chall.itfestmicroipb.web.id 31xxx`. HTTPS tetap
digunakan untuk website GZCTF pada VPS Web.

Jika K3s masih memakai rentang bawaan, izinkan NodePort berikut di firewall VPS
Challenge:

```bash
nft add rule inet filter input tcp dport 30000-32767 accept
```

Jangan menjalankan perintah itu dua kali tanpa memeriksa ruleset. Verifikasi:

```bash
nft list ruleset
k3s kubectl get nodes -o wide
k3s kubectl get svc -A
```

Jika konfigurasi K3s milikmu sudah menggunakan rentang `20000-50000`, izinkan
rentang tersebut, bukan rentang bawaan.

## 3. Isi challenge di dashboard GZCTF

Buat tiap challenge sebagai **Dynamic Container**. Jangan tambahkan environment
variable sendiri: GZCTF otomatis menginjeksi `GZCTF_FLAG` saat Pod tim dibuat.

| Challenge | Image | Port | CPU | Memory | Storage | Flag template |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| Nguyen++ | `ghcr.io/cybersecurityipb/micro2026-nguyenpp:sha-...` | 5000 | 10 (1 vCPU) | 512 MiB | 512 MiB | `ITFest26{nguY3n1us_st3Rn1us_p1us_p1us_4rch1v3_[TEAM_HASH]}` |
| broken | `ghcr.io/cybersecurityipb/micro2026-broken:sha-...` | 1337 | 10 (1 vCPU) | 1024 MiB | 2048 MiB | `ITFest26{thank_you_so_much_for_the_gifts_ILY_mom_lt3_[TEAM_HASH]}` |
| kopdes | `ghcr.io/cybersecurityipb/micro2026-kopdes:sha-...` | 9999 | 5 (0.5 vCPU) | 256 MiB | 512 MiB | `ITFest26{k4l4u_4ku_51h_p4571_m111h_b4n9_durrr_j4d1_k37u4_k0pd35_51hhhhhh_[TEAM_HASH]}` |
| oktagram | `ghcr.io/cybersecurityipb/micro2026-oktagram:sha-...` | 1337 | 10 (1 vCPU) | 1024 MiB | 1024 MiB | `ITFest26{w0w_k3r3n_mff_m4s1_5k1ll_15u_bu4t_50al_m4s1_ny0b4_ny0b4_mw3h3h3_[TEAM_HASH]}` |

Angka CPU di tabel mengikuti UI GZCTF yang memakai satuan 0,1 core. Jika fork
GZCTF-mu menampilkan vCPU secara langsung, masukkan nilai dalam tanda kurung.
Aktifkan isolasi jaringan keluar jika challenge tidak membutuhkan internet.

Upload hanya handout pemain, bukan folder `server`, solver, file `private`, atau
flag lokal. Kandidat handout saat ini:

- Nguyen++: `attachments/chall.sage` dan informasi koneksi.
- broken: `handouts/chall.zip`.
- kopdes: `player/dist.zip`.
- oktagram: buat ZIP dari materi player yang memang ingin dibagikan; jangan
  masukkan flag lokal.

## 4. Smoke test sebelum publish

Urutannya untuk setiap challenge:

1. Simpan challenge dalam kondisi belum terlihat oleh peserta.
2. Dari akun tim uji, buat instance.
3. Pastikan Service NodePort muncul dan Pod berstatus `Running`.
4. Sambungkan dua kali untuk memastikan restart/reconnect tetap menerima
   service yang benar.
5. Jalankan solver resmi terhadap endpoint tim uji dan pastikan flag yang keluar
   diterima GZCTF untuk tim itu serta ditolak oleh tim uji lain.
6. Hapus instance tim uji, lalu pastikan Pod dan Service ikut hilang.

Perintah observasi di VPS Challenge:

```bash
k3s kubectl get pods,svc -A -o wide
k3s kubectl get events -A --sort-by=.lastTimestamp | tail -n 50
k3s crictl images | grep micro2026
```

Untuk melihat log, ambil namespace dan nama Pod dari perintah pertama:

```bash
k3s kubectl logs -n NAMESPACE POD_NAME --tail=200
```

Tes koneksi dari mesin lain:

```bash
nc -v chall.itfestmicroipb.web.id NODEPORT
```

## 5. Yang masih harus dikembalikan ke author

### Tampilan Bang Durr

Frontend memanggil `/api/session`, `/api/op`, dan `/api/verify`, tetapi ZIP tidak
memiliki backend, Dockerfile, entrypoint, atau penyimpanan flag server-side.
Minta author mengirim seluruh backend dan solver. Untuk GZCTF, backend dan
frontend harus berada dalam satu image dan listen pada satu port. Setelah itu
baru bisa diaudit sebagai Dynamic Container web.

### prime era

Challenge belum dapat dijalankan. `chall.py` memanggil `generate_basis` dan
`miller_rabin`, tetapi implementasinya tidak ada, dan README sendiri menyatakan
belum selesai. Minta author mengirim generator final, output attachment, solver,
dan flag template final.

### Clockwork

Saat ini ini adalah generator attachment offline, bukan service. Cara paling
sederhana adalah menjadikannya Static Attachment: jalankan generator sekali
dengan flag statis, lalu upload output tanpa `flag.txt`. Jika ingin Dynamic
Attachment per tim, jumlah pasangan attachment+flag harus disiapkan minimal
sebanyak jumlah tim; GZCTF tidak otomatis menjalankan `chall.py` untuk tiap tim.
