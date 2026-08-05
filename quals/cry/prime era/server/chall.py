#!/usr/bin/env python3

from Crypto.Util.number import isPrime
import json
import math
import os
import sys

with open("/tmp/.prime-era-flag", "rb") as f:
    FLAG = f.read().rstrip()

MIN_BITS = 3700
MAX_BITS = 4096
MAX_INPUT_BYTES = 32 * 1024

def send(data):
    print(json.dumps(data), flush=True)

def get_primes(count):
    primes = []
    number = 2

    while len(primes) < count:
        if all(number % p != 0 for p in primes if p * p <= number):
            primes.append(number)

        number = 3 if number == 2 else number + 2

    return primes

def miller_rabin(n, base):
    if n < 2 or n % 2 == 0:
        return n == 2

    d = n - 1
    s = 0

    while d % 2 == 0:
        d //= 2
        s += 1

    x = pow(base, d, n)

    if x == 1 or x == n - 1:
        return True

    for _ in range(s - 1):
        x = pow(x, 2, n)

        if x == n - 1:
            return True

    return False


def parse_number(value, name):
    text = str(value)

    if not text.isascii() or not text.isdigit():
        raise ValueError(f"{name} must be a positive decimal integer")

    if len(text) > len(str(1 << MAX_BITS)):
        raise ValueError(f"{name} is too large")

    return int(text)


def main():
    print(f"Hi, welcome to ITFest 2026")
    print(f"goodluck create your own RSA")

    e = 65537   
    bases = get_primes(150)
    message = int.from_bytes(FLAG, "big")

    line = sys.stdin.buffer.readline(MAX_INPUT_BYTES + 1)

    if not line:
        send({"status": "error", "error": "no submission received"})
        return

    if len(line) > MAX_INPUT_BYTES:
        send({"status": "error", "error": "submission is too large"})
        return

    try:
        data = json.loads(line)

        if not isinstance(data, dict):
            raise ValueError("submission must be a JSON object")

        n = parse_number(data.get("n"), "n")
        raw_factors = data.get("factors")

        if not isinstance(raw_factors, list) or len(raw_factors) != 3:
            raise ValueError("factors must contain exactly three integers")

        factors = [
            parse_number(value, f"factors[{i}]")
            for i, value in enumerate(raw_factors)
        ]

        if not MIN_BITS <= n.bit_length() <= MAX_BITS:
            raise ValueError(f"n must be between {MIN_BITS} and {MAX_BITS} bits")
        if n % 2 == 0:
            raise ValueError("n must be odd")
        if len(set(factors)) != 3 or min(factors) <= 1:
            raise ValueError("factors must be distinct and greater than one")
        if math.prod(factors) != n:
            raise ValueError("factors do not multiply to n")
        if not all(isPrime(factors) for factors in factors):
            raise ValueError("all factors must be prime")
        if not all(miller_rabin(n, base) for base in bases):
            raise ValueError("n failed Miller-Rabin")

        lambda_n = math.lcm(*(factor - 1 for factor in factors))

        if math.gcd(e, lambda_n) != 1:
            raise ValueError("e is not invertible modulo lambda")

        if message >= n:
            raise ValueError("n is too small for the flag")

        send({
            "status": "ok",
            "n": n,
            "e": e,
            "c": pow(message, e, n),
        })  

    except (ValueError, TypeError) as error:
        send({"status": "error", "error": str(error)})

if __name__ == "__main__":
    main()
