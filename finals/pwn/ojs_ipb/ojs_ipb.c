/*
 * ============================================================================
 *  ojs_ipb.c — "OJS IPB: Manuscript Submission System"
 * ============================================================================
 *  CTF pwn challenge (medium) — tema simulasi Open Journal System (OJS) IPB.
 *
 *  Sistem manajemen naskah jurnal berbasis CLI:
 *    1. Submit Manuscript   -> alokasi Manuscript, isi judul, pasang print_title
 *    2. View Manuscript     -> dispatch via function pointer print_title
 *    3. Withdraw Manuscript -> free() ... tapi lupa NULL-kan pointer   (BUG #1)
 *    4. Upload Revision     -> alokasi generik + baca 24 byte mentah
 *    5. Search Manuscript   -> printf(buf) langsung                     (BUG #2)
 *    6. Exit
 *
 *  Dua kerentanan yang disengaja (independen, bisa digabung jadi satu chain):
 *
 *    BUG #1  Use-After-Free (dangling pointer)
 *            Withdraw meng-free chunk Manuscript tapi TIDAK mengeset
 *            manuscripts[idx] = NULL. Chunk masuk tcache bin (glibc);
 *            alokasi berikutnya berukuran sama (lewat Upload Revision)
 *            akan mereuse chunk yang sama (LIFO). Isi struct lalu bisa
 *            ditimpa penuh (16 byte title + 8 byte function pointer)
 *            => arbitrary call lewat print_title.
 *
 *    BUG #2  Format String Vulnerability
 *            Search Manuscript membaca keyword ke buffer lokal lalu
 *            memanggil printf(buf) tanpa format specifier. Leak libc/PIE
 *            cukup memakai %n$p pada index stack yang tepat.
 *
 *  Catatan: TIDAK ada fungsi win()/backdoor. Tujuan akhir adalah ret2libc:
 *  overwrite function pointer print_title -> system() di libc, dengan argumen
 *  title berisi "/bin/sh\x00".
 *
 *  Compile: gcc -o ojs_ipb ojs_ipb.c -Wl,-z,relro,-z,now
 *  (PIE aktif default, Full RELRO, NX, canary default)
 * ============================================================================
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#define MAX_MANUSCRIPTS 5

/* ============================================================================
 *  Struktur data: satu naskah jurnal.
 *  sizeof(Manuscript) = 16 (title) + 8 (function pointer) = 24 byte
 *  (ukuran chunk 0x20; tcache reuse antara Submit dan Upload Revision
 *   bergantung pada ukuran ini — jangan diubah!)
 * ==========================================================================*/
typedef struct {
    char title[16];            /* judul naskah, maks 15 karakter + NUL */
    void (*print_title)(char *); /* function pointer pencetak judul      */
} Manuscript;

Manuscript *manuscripts[MAX_MANUSCRIPTS];   /* meja editorial: slot 0..4 */

/* ---------------------------------------------------------------------------
 *  read_input: baca maks (size-1) byte, potong trailing newline,
 *  NUL-terminate di dalam buffer (aman, tidak pernah out-of-bounds).
 * -------------------------------------------------------------------------*/
static ssize_t read_input(char *buf, size_t size) {
    ssize_t n = read(0, buf, size - 1);
    if (n <= 0)
        return -1;
    if (buf[n - 1] == '\n')
        buf[n - 1] = '\0';
    buf[n] = '\0';
    return n;
}

/* ---------------------------------------------------------------------------
 *  read_exact: baca persis len byte (loop). Dipakai untuk upload revisi
 *  supaya byte mentah selalu utuh walau koneksi terpecah-pecah.
 * -------------------------------------------------------------------------*/
static int read_exact(char *buf, size_t len) {
    size_t got = 0;
    while (got < len) {
        ssize_t n = read(0, buf + got, len - got);
        if (n <= 0)
            return -1;
        got += (size_t)n;
    }
    return 0;
}

/* ---------------------------------------------------------------------------
 *  print_title: fungsi LEGIT untuk mencetak judul naskah.
 * -------------------------------------------------------------------------*/
void print_title(char *title) {
    printf("Judul naskah: %s\n", title);
}

static void banner(void) {
    puts("==================================================================");
    puts("        OJS IPB — Manuscript Submission System");
    puts("        Open Journal Systems — Institut Pertanian Bogor");
    puts("        (Simulasi sistem submission naskah jurnal, versi CLI)");
    puts("==================================================================");
}

static void menu(void) {
    puts("");
    puts("---------------------- MENU EDITORIAL ----------------------");
    puts("  1. Submit Manuscript");
    puts("  2. View Manuscript");
    puts("  3. Withdraw Manuscript");
    puts("  4. Upload Revision");
    puts("  5. Search Manuscript");
    puts("  6. Exit");
    puts("-------------------------------------------------------------");
}

/* ============================================================================
 *  1) Submit Manuscript
 *     Alokasi Manuscript (malloc 24 byte), isi judul, pasang function pointer
 *     ke print_title (legit), simpan pointer di slot meja editorial.
 * ==========================================================================*/
static void submit_manuscript(void) {
    int idx;
    for (idx = 0; idx < MAX_MANUSCRIPTS; idx++)
        if (manuscripts[idx] == NULL)
            break;
    if (idx == MAX_MANUSCRIPTS) {
        puts("Meja editorial penuh. Tarik (withdraw) dulu beberapa naskah.");
        return;
    }

    Manuscript *m = malloc(sizeof(Manuscript));
    if (!m) {
        puts("Gagal mengalokasikan ruang naskah.");
        return;
    }

    printf("Judul naskah (maks 15 karakter): ");
    if (read_input(m->title, sizeof(m->title)) < 0) {
        free(m);
        return;
    }
    m->print_title = print_title;   /* function pointer legit */

    manuscripts[idx] = m;
    printf("Naskah berhasil disubmit ke OJS IPB (slot %d).\n", idx);
}

/* ============================================================================
 *  2) View Manuscript
 *     Tampilkan metadata naskah dengan dispatch lewat function pointer.
 *     Di sinilah overwrite print_title -> system("/bin/sh") akan terpicu.
 * ==========================================================================*/
static void view_manuscript(void) {
    int idx;
    char tmp[8];

    printf("Indeks naskah yang ingin dilihat (0-%d): ", MAX_MANUSCRIPTS - 1);
    if (read_input(tmp, sizeof(tmp)) < 0)
        return;
    idx = atoi(tmp);
    if (idx < 0 || idx >= MAX_MANUSCRIPTS) {
        puts("Indeks tidak valid.");
        return;
    }
    if (manuscripts[idx] == NULL) {
        puts("Tidak ada naskah pada indeks tersebut.");
        return;
    }

    Manuscript *m = manuscripts[idx];
    printf("Menampilkan metadata naskah indeks %d...\n", idx);
    m->print_title(m->title);
}

/* ============================================================================
 *  3) Withdraw Manuscript
 *
 *     [BUG #1] Use-After-Free / dangling pointer
 *     ---------------------------------------------------------------
 *     free(manuscripts[idx]) TANPA mengeset manuscripts[idx] = NULL.
 *     Pointer di array tetap menunjuk ke chunk yang sudah di-free.
 *     Chunk 0x20 masuk tcache bin (LIFO), sehingga Upload Revision
 *     (alokasi 24 byte) akan mendapat chunk yang SAMA persis.
 *     Setelah ditimpa, View akan memanggil function pointer hasil
 *     timpaan -> arbitrary call.
 *     ---------------------------------------------------------------
 * ==========================================================================*/
static void withdraw_manuscript(void) {
    int idx;
    char tmp[8];

    printf("Indeks naskah yang ditarik (0-%d): ", MAX_MANUSCRIPTS - 1);
    if (read_input(tmp, sizeof(tmp)) < 0)
        return;
    idx = atoi(tmp);
    if (idx < 0 || idx >= MAX_MANUSCRIPTS) {
        puts("Indeks tidak valid.");
        return;
    }
    if (manuscripts[idx] == NULL) {
        puts("Tidak ada naskah pada indeks tersebut.");
        return;
    }

    free(manuscripts[idx]);
    /* BUG #1: manuscripts[idx] TIDAK di-NULL-kan di sini -> dangling pointer. */

    puts("Naskah berhasil ditarik (withdrawn) dari meja editorial.");
}

/* ============================================================================
 *  4) Upload Revision
 *     Alokasi "generik" seukuran sizeof(Manuscript), lalu baca 24 byte
 *     MENTAH tanpa validasi. Byte mentah ini menimpa title + print_title
 *     pada chunk yang baru di-reuse dari tcache (jika ada withdraw).
 *     ---------------------------------------------------------------
 *     (Bukan bug tersendiri, tapi fitur yang dipakai SOLVER untuk
 *      meng-overwrite chunk hasil UAF: 16 byte "/bin/sh\x00"+pad,
 *      8 byte alamat system()).
 * ==========================================================================*/
static void upload_revision(void) {
    int idx;
    char tmp[8];

    printf("Indeks naskah yang direvisi (0-%d): ", MAX_MANUSCRIPTS - 1);
    if (read_input(tmp, sizeof(tmp)) < 0)
        return;
    idx = atoi(tmp);
    if (idx < 0 || idx >= MAX_MANUSCRIPTS) {
        puts("Indeks tidak valid.");
        return;
    }
    if (manuscripts[idx] == NULL) {
        puts("Tidak ada naskah pada indeks tersebut.");
        return;
    }

    void *revision = malloc(sizeof(Manuscript));
    if (!revision) {
        puts("Gagal mengalokasikan buffer revisi.");
        return;
    }

    puts("Unggah isi revisi (24 byte mentah, tanpa newline):");
    if (read_exact(revision, sizeof(Manuscript)) < 0) {
        puts("Gagal membaca isi revisi.");
        free(revision);
        return;
    }

    puts("Revisi berhasil diunggah ke meja editorial.");
}

/* ============================================================================
 *  5) Search Manuscript
 *
 *     [BUG #2] Format String Vulnerability
 *     ---------------------------------------------------------------
 *     Keyword dibaca ke buffer lokal (256 byte) lalu LANGSUNG dipakai
 *     sebagai format string: printf(buf). Input dengan specifier seperti
 *     %p / %n$p akan membocorkan isi register + stack (leak libc/PIE).
 *     ---------------------------------------------------------------
 * ==========================================================================*/
static void search_manuscript(void) {
    char buf[256];

    puts("Cari judul naskah berdasarkan keyword (maks 255 karakter):");
    if (read_input(buf, sizeof(buf)) < 0)
        return;

    /* BUG #2: printf(buf) tanpa format specifier -> format string vuln. */
    printf(buf);
    printf("\n");
    puts("Hasil pencarian di atas menampilkan judul yang cocok dengan keyword.");
}

/* ============================================================================
 *  main
 * ==========================================================================*/
int main(void) {
    int choice;
    char tmp[8];

    setvbuf(stdout, NULL, _IONBF, 0);   /* unbuffered, penting utk socket */
    setvbuf(stdin, NULL, _IONBF, 0);

    banner();

    for (;;) {
        menu();
        printf("> ");
        if (read_input(tmp, sizeof(tmp)) < 0)
            break;
        choice = atoi(tmp);

        switch (choice) {
            case 1: submit_manuscript();   break;
            case 2: view_manuscript();     break;
            case 3: withdraw_manuscript(); break;
            case 4: upload_revision();     break;
            case 5: search_manuscript();   break;
            case 6:
                puts("Terima kasih. Sampai jumpa di terbitan berikutnya!");
                return 0;
            default:
                puts("Opsi tidak valid. Gunakan angka 1-6.");
                break;
        }
    }
    return 0;
}
