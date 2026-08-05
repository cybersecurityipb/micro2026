#include <stdio.h>
#include <string.h>

int main() {
    char input[100];
    unsigned char key[] = {0x13, 0x37, 0x42, 0x99};
    unsigned char encoded[] = {
        0x5a, 0x63, 0x04, 0xfc, 0x60, 0x43, 0x70, 0xaf, 0x68, 0x4f,
        0x72, 0xeb, 0x4c, 0x06, 0x31, 0xc6, 0x76, 0x4d, 0x1d, 0xab,
        0x4c, 0x45, 0x71, 0xef, 0x6e
    };
    int enc_len = sizeof(encoded);

    printf("=== ITFest26 Warm Up: Baby Crackme ===\n");
    printf("Enter the flag: ");
    if (scanf("%99s", input) != 1) {
        return 1;
    }

    if ((int)strlen(input) != enc_len) {
        printf("Nope, wrong length.\n");
        return 1;
    }

    int correct = 1;
    for (int i = 0; i < enc_len; i++) {
        unsigned char c = (unsigned char)input[i] ^ key[i % 4];
        if (c != encoded[i]) {
            correct = 0;
            break;
        }
    }

    if (correct) {
        printf("Correct! You got the flag.\n");
    } else {
        printf("Wrong flag, try again.\n");
    }

    return 0;
}
