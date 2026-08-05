#!/usr/bin/env python3

import argparse
import json
import math
import os
import random
import secrets
import socket
import sys
from pathlib import Path
from typing import BinaryIO

import arnault

BASE_COUNT = 150
MIN_BITS = 3700
MAX_BITS = 4096
e = 65537

def generate_modulus(
    *,
    workers,
    seed,
    residue_attempts,
    search_span,
    block_size,
    sieve_limit,
    batch_size,
):
    bases = arnault.first_primes(BASE_COUNT)
    k2, k3 = arnault.choose_k_pair(BASE_COUNT)
    actual_seed = seed if seed is not None else secrets.randbits(128)
    rng = random.Random(actual_seed)

    if sieve_limit <= bases[-1]:
        small_sieve = []
    else:
        small_sieve = arnault.sieve_primes(sieve_limit, bases[-1])

    total_survivors = 0
    print(
        f"[+] generating for {BASE_COUNT} bases (2..{bases[-1]}), "
        f"k2={k2}, k3={k3}",
        file=sys.stderr,
    )
    print(
        f"[+] target={MIN_BITS}..{MAX_BITS} bits, seed={actual_seed}, "
        f"workers={workers}",
        file=sys.stderr,
    )

    for attempt in range(1, residue_attempts + 1):
        residue, modulus = arnault.build_progression(bases, k2, k3, rng)
        start_t = arnault.first_t_for_bits(
            residue, modulus, k2, k3, MIN_BITS
        )
        forbidden = arnault.forbidden_t_residues(
            residue, modulus, k2, k3, small_sieve
        )
        candidates = arnault.sieved_t_values(
            start_t, search_span, block_size, forbidden
        )
        print(
            f"[+] attempt {attempt}: L={modulus.bit_length()} bits, "
            f"start_t={start_t}",
            file=sys.stderr,
        )
        found, tested = arnault.search_progression(
            residue,
            modulus,
            k2,
            k3,
            candidates,
            workers,
            batch_size,
        )
        total_survivors += tested
        if found is None:
            continue

        t, p1, p2, p3 = found
        factors = (p1, p2, p3)
        n = math.prod(factors)
        if n.bit_length() > MAX_BITS:
            raise RuntimeError(
                f"generated N is {n.bit_length()} bits, above MAX_BITS={MAX_BITS}"
            )

        lambda_n = math.lcm(p1 - 1, p2 - 1, p3 - 1)
        if math.gcd(e, lambda_n) != 1:
            print("[!] e is not invertible; trying another residue", file=sys.stderr)
            continue

        arnault.verify_certificate(n, factors, bases, direct_mr=True)
        print(
            f"[+] found N={n.bit_length()} bits after {total_survivors:,} "
            "sieve survivors",
            file=sys.stderr,
        )
        return {
            "base_count": BASE_COUNT,
            "min_bits": MIN_BITS,
            "max_bits": MAX_BITS,
            "e": e,
            "seed": actual_seed,
            "n": n,
            "p1": p1,
            "p2": p2,
            "p3": p3,
            "t": t,
        }

    raise RuntimeError(
        "no prime triple found; increase --search-span/--residue-attempts "
        "or choose another --seed"
    )

def load_or_generate(args: argparse.Namespace):
    if args.instance.exists() and not args.regenerate:
        raw = json.loads(args.instance.read_text(encoding="utf-8"))
        instance = {key: int(value) for key, value in raw.items()}
        expected = (BASE_COUNT, MIN_BITS, MAX_BITS, e)
        actual = (
            instance.get("base_count"),
            instance.get("min_bits"),
            instance.get("max_bits"),
            instance.get("e"),
        )
        if actual != expected:
            raise RuntimeError(
                "cached instance parameters differ from this solver; "
                "use --regenerate"
            )
        factors = (instance["p1"], instance["p2"], instance["p3"])
        if math.prod(factors) != instance["n"]:
            raise RuntimeError("cached instance has an invalid factorisation")
        print(f"[+] loaded cached instance: {args.instance}", file=sys.stderr)
        return instance

    instance = generate_modulus(
        workers=args.workers,
        seed=args.seed,
        residue_attempts=args.residue_attempts,
        search_span=args.search_span,
        block_size=args.block_size,
        sieve_limit=args.sieve_limit,
        batch_size=args.batch_size,
    )
    args.instance.write_text(
        json.dumps({key: str(value) for key, value in instance.items()}, indent=2)
        + "\n",
        encoding="utf-8",
    )
    print(f"[+] saved reusable instance: {args.instance}", file=sys.stderr)
    return instance


class Connection:
    def __init__(self, reader: BinaryIO, writer: BinaryIO, closer):
        self.reader = reader
        self.writer = writer
        self.closer = closer

    def recvline(self):
        line = self.reader.readline()
        if not line:
            raise RuntimeError("challenge closed the connection unexpectedly")
        return line

    def send_json(self, value):
        payload = json.dumps(value, separators=(",", ":")).encode() + b"\n"
        self.writer.write(payload)
        self.writer.flush()

    def close(self):
        self.closer()

def connect_remote(host, port):
    sock = socket.create_connection((host, port), timeout=30)
    reader = sock.makefile("rb")
    writer = sock.makefile("wb")

    def close() -> None:
        reader.close()
        writer.close()
        sock.close()

    return Connection(reader, writer, close)


def solve_challenge(connection, instance):
    factors = (instance["p1"], instance["p2"], instance["p3"])

    connection.send_json(
        {
            "n": str(instance["n"]),
            "factors": [str(factor) for factor in factors],
        }
    )

    response = None
    while response is None:
        line = connection.recvline()
        try:
            candidate = json.loads(line)
        except json.JSONDecodeError:
            print(line.decode(errors="replace").rstrip())
            continue
        if not isinstance(candidate, dict):
            print(line.decode(errors="replace").rstrip())
            continue
        response = candidate

    if response.get("status") != "ok":
        raise RuntimeError(f"challenge rejected the instance: {response}")

    n = int(response["n"])
    exponent = int(response["e"])
    ciphertext = int(response["c"])

    lambda_n = math.lcm(*(factor - 1 for factor in factors))
    private_exponent = pow(exponent, -1, lambda_n)
    plaintext_integer = pow(ciphertext, private_exponent, n)
    if pow(plaintext_integer, exponent, n) != ciphertext:
        raise RuntimeError("RSA decryption verification failed")

    length = max(1, (plaintext_integer.bit_length() + 7) // 8)
    return plaintext_integer.to_bytes(length, "big")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("host")
    parser.add_argument("port", type=int)
    parser.add_argument("--workers", type=int, default=max(1, os.cpu_count() or 1))
    parser.add_argument("--seed", type=int)
    parser.add_argument("--residue-attempts", type=int, default=64)
    parser.add_argument("--search-span", type=int, default=4_000_000)
    parser.add_argument("--block-size", type=int, default=1_000_000)
    parser.add_argument("--sieve-limit", type=int, default=1_000_000)
    parser.add_argument("--batch-size", type=int, default=256)
    parser.add_argument("--instance", type=Path, default=Path("prime_era_instance.json"))
    parser.add_argument("--regenerate", action="store_true")
    args = parser.parse_args()

    if args.host is not None and args.port is None:
        parser.error("--port is required with --host")
    if args.workers < 1:
        parser.error("--workers must be positive")

    instance = load_or_generate(args)
    connection = (
        connect_remote(args.host, args.port)
        if args.host is not None
        else connect_local(args.local)
    )
    try:
        plaintext = solve_challenge(connection, instance)
    finally:
        connection.close()

    try:
        print(plaintext.decode())
    except UnicodeDecodeError:
        print(plaintext.hex())

if __name__ == "__main__":
    main()
