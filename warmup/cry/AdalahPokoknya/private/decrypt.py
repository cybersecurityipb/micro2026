OFFSET = 31


def decrypt(ciphertext):
    ciphertext = ciphertext.strip()

    if ciphertext.startswith("[") and ciphertext.endswith("]"):
        ciphertext = ciphertext[1:-1]

    decoded_words = []

    for encoded_word in ciphertext.split("\\"):
        if not encoded_word:
            continue

        decoded_word = "".join(
            chr(len(encoded_character) + OFFSET)
            for encoded_character in encoded_word.split("-")
        )

        decoded_words.append(decoded_word)

    return " ".join(decoded_words)


with open("out (9).txt", "r", encoding="ascii") as file:
    ciphertext = file.read().strip()

# Decode lapisan luar
plaintext = decrypt(ciphertext)

print(plaintext)
# Hasil lapisan luar dianggap sebagai ciphertext flag
encoded_flag = plaintext

# Decode lapisan flag
flag = decrypt(encoded_flag).strip()

print(flag)