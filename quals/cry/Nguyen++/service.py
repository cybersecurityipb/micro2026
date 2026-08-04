#!/usr/bin/env python3
import hashlib
import json
import os

from Crypto.Cipher import AES
from Crypto.Util.Padding import pad


INSTANCE_PATH = os.environ.get("INSTANCE_PATH", "instance.json")


def send(s):
    print(s, end="", flush=True)


def bytes_to_long(data):
    return int.from_bytes(data, "big")


with open(INSTANCE_PATH) as f:
    instance = json.load(f)


def encrypt_flag():
    flag = os.environ.get(
        "GZCTF_FLAG",
        "ITFest26{nguY3n1us_st3Rn1us_p1us_p1us_4rch1v3_local}",
    ).encode()
    key = hashlib.sha256(str(instance["target_x"]).encode()).digest()[:16]
    cipher = AES.new(key, AES.MODE_CBC, b"\0" * 16)
    return cipher.encrypt(pad(flag, 16))


def format_points(points):
    return repr([(int(x), int(y)) for x, y in points])


def unlock_archive():
    magic = os.urandom(17)
    magic_num = bytes_to_long(magic)

    send(f"Magic: {magic.hex()}\n")
    send("Could you use it to do encryption as hash?\n")

    n = int(input("N:> "))
    e = int(input("E:> "))
    data = bytes.fromhex(input("data:> "))

    h = bytes_to_long(hashlib.sha384(data).digest())
    m = bytes_to_long(data)
    return n >> (384 - 17 * 8) == magic_num and pow(m, e, n) == h


unlocked = False

send("nguyen++ archive\n")
send("Some points are archived behind old RSA magic.\n\n")

while True:
    send("1. get_gift\n")
    send("2. get_sample_points\n")
    send("3. unlock_archive\n")
    send("4. get_points\n")
    send("5. encrypt_flag\n")
    send("6. quit\n")
    send("> ")

    choice = input().strip()

    if choice == "1":
        send(f"gift = {instance['gift']}\n\n")

    elif choice == "2":
        points = instance["points"][:16]
        send(f"shown = {len(points)}\n")
        send(f"points = {format_points(points)}\n\n")

    elif choice == "3":
        unlocked = unlock_archive()
        if unlocked:
            send("archive unlocked\n\n")
        else:
            send("try harder!!!\n\n")

    elif choice == "4":
        if unlocked:
            points = instance["points"]
            send(f"shown = {len(points)}\n")
            send(f"points = {format_points(points)}\n\n")
        else:
            send("archive locked\n\n")

    elif choice == "5":
        send(f"target_coeffs = {instance['target_coeffs']}\n")
        send(f"flagct = {encrypt_flag()!r}\n\n")

    elif choice == "6":
        send("bye\n")
        break
