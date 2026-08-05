import re

ASCII_MIN = 32
ASCII_MAX = 126
OFFSET = 31

with open("flag.txt", "r", encoding="ascii") as f:
    FLAG = f.read().strip()


def encode_character(character: str) -> str:
    ascii_value = ord(character)

    if not ASCII_MIN <= ascii_value <= ASCII_MAX:
        raise ValueError(
            f"Karakter {character!r} bukan ASCII printable."
        )

    return "|" * (ascii_value - OFFSET)

        
def decode_character(encoded: str) -> str:
    if not encoded or any(character != "|" for character in encoded):
        raise ValueError(
            f"Representasi karakter tidak valid: {encoded!r}"
        )

    ascii_value = len(encoded) + OFFSET

    if not ASCII_MIN <= ascii_value <= ASCII_MAX:
        raise ValueError(
            f"Nilai ASCII tidak valid: {ascii_value}"
        )

    return chr(ascii_value)


def encrypt(text: str) -> str:
    encrypted_sentences = []

    for sentence in text.splitlines():
        words = sentence.split(" ")
        encrypted_words = []

        for word in words:
            encrypted_characters = [
                encode_character(character)
                for character in word
            ]

            encrypted_words.append(
                "-".join(encrypted_characters)
            )

        encrypted_sentence = "\\".join(encrypted_words)
        encrypted_sentences.append(f"[{encrypted_sentence}]")

    return "".join(encrypted_sentences)


def decrypt(ciphertext: str) -> str:
    encoded_sentences = re.findall(
        r"\[([^\[\]]*)\]",
        ciphertext
    )

    reconstructed = "".join(
        f"[{sentence}]"
        for sentence in encoded_sentences
    )

    if reconstructed != ciphertext:
        raise ValueError("Format ciphertext tidak valid.")

    decoded_sentences = []

    for encoded_sentence in encoded_sentences:
        encoded_words = encoded_sentence.split("\\")
        decoded_words = []

        for encoded_word in encoded_words:
            if encoded_word == "":
                decoded_words.append("")
                continue

            encoded_characters = encoded_word.split("-")

            decoded_word = "".join(
                decode_character(character)
                for character in encoded_characters
            )

            decoded_words.append(decoded_word)

        decoded_sentences.append(" ".join(decoded_words))

    return "\n".join(decoded_sentences)


encoded_flag = encrypt(FLAG)

text = (
    "Halo semua, selamat datang di ITFest 2026. "
    "Maaf jika mengecewakan. BTW buat warm up maap dukun dikit. "
    f"Selamat mengerjakan. Enjoyy {encoded_flag}."
)

ciphertext = encrypt(text)

print(ciphertext)       