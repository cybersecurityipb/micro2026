#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

void proses_input() {
    char nama[64];

    printf("=== SIGAP ===\n");
    printf("Nama pelapor: ");
    fflush(stdout);

    fgets(nama, sizeof(nama), stdin);
    nama[strcspn(nama, "\n")] = 0;

    printf("Laporan diterima: ");
    printf(nama);
    printf("\n");
}

int main() {
    setvbuf(stdout, NULL, _IONBF, 0);
    setvbuf(stdin, NULL, _IONBF, 0);

    while (1) {
        proses_input();
    }
}
