#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

void win() {
    char flag[256];
    FILE *f = fopen("/flag.txt", "r");
    if (!f) {
        puts("Flag file not found, please contact admin.");
        exit(1);
    }
    if (fgets(flag, sizeof(flag), f)) {
        printf("%s", flag);
    }
    fclose(f);
}

void vuln() {
    char buffer[64];
    printf("Tell me something: ");
    fflush(stdout);
    read(0, buffer, 0x200); // intentionally oversized read -> stack buffer overflow
    printf("You said: %s\n", buffer);
}

int main() {
    setvbuf(stdout, NULL, _IONBF, 0);
    setvbuf(stdin, NULL, _IONBF, 0);

    printf("=== ITFest26 Warm Up ===\n");
    vuln();
    printf("Thanks, bye!\n");
    return 0;
}
