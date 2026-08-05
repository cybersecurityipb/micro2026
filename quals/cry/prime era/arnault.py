#!/usr/bin/env python3
"""Fresh Arnault strong-pseudoprime constructor.

Generate a new composite N=p1*p2*p3 which passes Miller-Rabin for either:
  * the first COUNT prime bases; or
  * every prime base strictly below BOUND.

Examples:
    python fresh_arnault.py --count 18
    python fresh_arnault.py --bound 64 --min-bits 600
    python fresh_arnault.py --count 100 --show-factors

gmpy2 is optional but strongly recommended for counts above roughly 40.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import itertools
import json
import math
import random
import secrets
import time
from pathlib import Path
import gmpy2

K_PAIRS = (
    (5, 13, 41),
    (10, 41, 101),
    (16, 113, 173),
    (40, 233, 241),
    (100, 641, 677),
    (168, 1013, 2053),       # all prime bases below 1000
    (256, 2633, 5881),
)
MAX_COUNT = K_PAIRS[-1][0]
MAX_BOUND = 1621  # excludes 1621 itself, therefore selects the first 256 primes

_WORKER_PARAMETERS: tuple[int, int, int, int] | None = None


def first_primes(count: int) -> list[int]:
    if count < 1:
        return []
    if gmpy2 is not None:
        result: list[int] = []
        value = 1
        while len(result) < count:
            value = int(gmpy2.next_prime(value))
            result.append(value)
        return result

    result = []
    candidate = 2
    while len(result) < count:
        if all(candidate % prime for prime in result if prime * prime <= candidate):
            result.append(candidate)
        candidate = 3 if candidate == 2 else candidate + 2
    return result


def primes_below(bound: int) -> list[int]:
    if bound <= 2:
        return []
    sieve = bytearray(b"\x01") * bound
    sieve[:2] = b"\x00\x00"
    for prime in range(2, math.isqrt(bound - 1) + 1):
        if sieve[prime]:
            start = prime * prime
            sieve[start::prime] = b"\x00" * (
                (bound - 1 - start) // prime + 1
            )
    return [value for value, flag in enumerate(sieve) if flag]


def jacobi(a: int, n: int) -> int:
    if n <= 0 or n % 2 == 0:
        raise ValueError("Jacobi denominator must be positive and odd")
    if gmpy2 is not None:
        return int(gmpy2.jacobi(a, n))

    a %= n
    result = 1
    while a:
        while a % 2 == 0:
            a //= 2
            if n % 8 in (3, 5):
                result = -result
        a, n = n, a
        if a % 4 == n % 4 == 3:
            result = -result
        a %= n
    return result if n == 1 else 0


def mr_round(n: int, base: int) -> bool:
    d = n - 1
    s = 0
    while d % 2 == 0:
        s += 1
        d //= 2

    x = int(gmpy2.powmod(base, d, n)) if gmpy2 is not None else pow(base, d, n)
    if x in (1, n - 1):
        return True
    for _ in range(s - 1):
        x = x * x % n
        if x == n - 1:
            return True
    return False


def probable_prime(n: int) -> bool:
    if gmpy2 is not None:
        return bool(gmpy2.is_prime(n))
    if n < 2:
        return False
    for small in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43):
        if n == small:
            return True
        if n % small == 0:
            return False
    # Portable fallback: a conservative probable-prime check.
    return all(
        mr_round(n, base)
        for base in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    )


def initialise_worker(residue: int, modulus: int, k2: int, k3: int) -> None:
    global _WORKER_PARAMETERS
    _WORKER_PARAMETERS = (residue, modulus, k2, k3)


def test_t_batch(values: list[int]):
    if _WORKER_PARAMETERS is None:
        raise RuntimeError("worker was not initialised")
    residue, modulus, k2, k3 = _WORKER_PARAMETERS
    for t in values:
        _, p1, p2, p3 = composite_at(residue, modulus, t, k2, k3)
        if probable_prime(p1) and probable_prime(p2) and probable_prime(p3):
            return t, p1, p2, p3
    return None


def generalized_crt(a: int, m: int, b: int, n: int) -> tuple[int, int]:
    """Merge x=a (mod m) and x=b (mod n), allowing non-coprime moduli."""
    divisor = math.gcd(m, n)
    if (b - a) % divisor:
        raise ValueError("incompatible CRT congruences")
    reduced_n = n // divisor
    step = ((b - a) // divisor) * pow(m // divisor, -1, reduced_n)
    step %= reduced_n
    modulus = m * reduced_n
    return (a + m * step) % modulus, modulus


def allowed_residues(base: int, k2: int, k3: int) -> list[int]:
    """Residues z mod 4a making a a non-residue modulo all three factors."""
    modulus = 4 * base
    result: list[int] = []
    for z in range(1, modulus, 2):
        valid = True
        for multiplier in (1, k2, k3):
            residue = (multiplier * (z - 1) + 1) % modulus
            residue = residue or modulus
            if math.gcd(residue, base) != 1 or jacobi(base, residue) != -1:
                valid = False
                break
        if valid:
            result.append(z)
    return result


def choose_k_pair(count: int) -> tuple[int, int]:
    for supported, k2, k3 in K_PAIRS:
        if count <= supported:
            return k2, k3
    raise ValueError(f"at most {MAX_COUNT} prime bases are currently supported")


def build_progression(
    bases: list[int], k2: int, k3: int, rng: random.Random
) -> tuple[int, int]:
    residue_sets = {
        base: allowed_residues(base, k2, k3)
        for base in bases
    }
    if any(not values for values in residue_sets.values()):
        bad = next(base for base, values in residue_sets.items() if not values)
        raise ValueError(f"chosen k pair has no allowed residues for base {bad}")

    # Base 2 fixes p1 modulo 8. Every odd-base congruence must agree modulo 4.
    # Some k-pairs permit both classes for base 2 even though only one class
    # is compatible with every odd base, so filter before choosing randomly.
    feasible_mod_8 = [
        candidate
        for candidate in residue_sets[2]
        if all(
            any(value % 4 == candidate % 4 for value in residue_sets[base])
            for base in bases[1:]
        )
    ]
    if not feasible_mod_8:
        raise ValueError("no globally compatible residue class modulo 8")
    residue_mod_8 = rng.choice(feasible_mod_8)
    residue = residue_mod_8
    modulus = 8

    for base in bases[1:]:
        compatible = [
            value
            for value in residue_sets[base]
            if value % 4 == residue_mod_8 % 4
        ]
        if not compatible:
            raise ValueError(f"no modulo-4-compatible residue for base {base}")
        selected = rng.choice(compatible)
        residue, modulus = generalized_crt(
            residue, modulus, selected, 4 * base
        )

    # Korselt conditions for p2-1=k2*(p1-1) and p3-1=k3*(p1-1).
    target_k2 = -pow(k3, -1, k2) % k2
    target_k3 = -pow(k2, -1, k3) % k3
    residue, modulus = generalized_crt(residue, modulus, target_k2, k2)
    residue, modulus = generalized_crt(residue, modulus, target_k3, k3)
    return residue, modulus


def composite_at(residue: int, modulus: int, t: int, k2: int, k3: int):
    p1 = residue + t * modulus
    p2 = k2 * (p1 - 1) + 1
    p3 = k3 * (p1 - 1) + 1
    return p1 * p2 * p3, p1, p2, p3


def first_t_for_bits(
    residue: int, modulus: int, k2: int, k3: int, min_bits: int
) -> int:
    if min_bits <= 0 or composite_at(residue, modulus, 1, k2, k3)[0].bit_length() >= min_bits:
        return 1

    low, high = 1, 2
    while composite_at(residue, modulus, high, k2, k3)[0].bit_length() < min_bits:
        low, high = high, high * 2
    while low + 1 < high:
        middle = (low + high) // 2
        if composite_at(residue, modulus, middle, k2, k3)[0].bit_length() < min_bits:
            low = middle
        else:
            high = middle
    return high


def sieve_primes(limit: int, minimum: int) -> list[int]:
    return [prime for prime in primes_below(limit + 1) if prime > minimum]


def forbidden_t_residues(
    residue: int,
    modulus: int,
    k2: int,
    k3: int,
    primes: list[int],
) -> list[tuple[int, tuple[int, ...]]]:
    result = []
    for prime in primes:
        forbidden = set()
        for multiplier in (1, k2, k3):
            constant = (multiplier * (residue - 1) + 1) % prime
            slope = (multiplier * modulus) % prime
            if slope:
                forbidden.add((-constant * pow(slope, -1, prime)) % prime)
            elif constant == 0:
                # Every t would make this factor divisible by prime.
                return [(1, (0,))]
        result.append((prime, tuple(forbidden)))
    return result


def sieved_t_values(
    start: int,
    span: int,
    block_size: int,
    forbidden: list[tuple[int, tuple[int, ...]]],
):
    end = start + span
    block_start = start
    while block_start < end:
        size = min(block_size, end - block_start)
        alive = bytearray(b"\x01") * size
        for prime, residues in forbidden:
            for residue in residues:
                offset = (residue - block_start) % prime
                if offset >= size:
                    continue
                count = (size - 1 - offset) // prime + 1
                alive[offset::prime] = b"\x00" * count
        for offset, flag in enumerate(alive):
            if flag:
                yield block_start + offset
        block_start += size


def batches(values, size: int):
    iterator = iter(values)
    while batch := list(itertools.islice(iterator, size)):
        yield batch


def search_progression(
    residue: int,
    modulus: int,
    k2: int,
    k3: int,
    t_values,
    workers: int,
    batch_size: int,
):
    """Test sieved t values sequentially or in bounded parallel batches."""
    if workers == 1:
        tested = 0
        for t in t_values:
            tested += 1
            _, p1, p2, p3 = composite_at(residue, modulus, t, k2, k3)
            if probable_prime(p1) and probable_prime(p2) and probable_prime(p3):
                return (t, p1, p2, p3), tested
        return None, tested

    batch_iterator = batches(t_values, batch_size)
    tested = 0
    maximum_pending = workers * 2
    try:
        pool = concurrent.futures.ProcessPoolExecutor(
            max_workers=workers,
            initializer=initialise_worker,
            initargs=(residue, modulus, k2, k3),
        )
    except (PermissionError, OSError) as error:
        print(f"[!] multiprocessing unavailable ({error}); using one worker")
        return search_progression(
            residue, modulus, k2, k3, t_values, 1, batch_size
        )

    with pool:
        pending: dict[concurrent.futures.Future, int] = {}

        for _ in range(maximum_pending):
            try:
                batch = next(batch_iterator)
            except StopIteration:
                break
            pending[pool.submit(test_t_batch, batch)] = len(batch)

        while pending:
            done, _ = concurrent.futures.wait(
                pending,
                return_when=concurrent.futures.FIRST_COMPLETED,
            )
            for future in done:
                tested += pending.pop(future)
                result = future.result()
                if result is not None:
                    for remaining in pending:
                        remaining.cancel()
                    return result, tested
                try:
                    batch = next(batch_iterator)
                except StopIteration:
                    continue
                pending[pool.submit(test_t_batch, batch)] = len(batch)
    return None, tested


def verify_certificate(
    composite: int,
    factors: tuple[int, int, int],
    bases: list[int],
    direct_mr: bool,
) -> None:
    if math.prod(factors) != composite or len(set(factors)) != 3:
        raise RuntimeError("factorisation check failed")
    if not all(probable_prime(prime) for prime in factors):
        raise RuntimeError("a generated factor is not prime")
    if not all((composite - 1) % (prime - 1) == 0 for prime in factors):
        raise RuntimeError("Korselt criterion failed")
    for base in bases:
        for prime in factors:
            if jacobi(base, prime) != -1:
                raise RuntimeError(f"Arnault certificate failed for base {base}")
    if direct_mr and not all(mr_round(composite, base) for base in bases):
        raise RuntimeError("direct Miller-Rabin verification failed")


def main() -> None:
    parser = argparse.ArgumentParser()
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--count", type=int, help="use the first COUNT prime bases")
    target.add_argument("--bound", type=int, help="use every prime base strictly below BOUND")
    parser.add_argument("--min-bits", type=int, default=0, help="minimum bit length of N")
    parser.add_argument("--seed", type=int, help="reproducible residue-selection seed")
    parser.add_argument("--residue-attempts", type=int, default=64)
    parser.add_argument("--search-span", type=int, default=2_000_000)
    parser.add_argument("--block-size", type=int, default=1_000_000)
    parser.add_argument(
        "--sieve-limit",
        type=int,
        default=0,
        help="small-prime sieve ceiling; 0 chooses adaptively",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=1,
        help="parallel primality-test workers (default: 1)",
    )
    parser.add_argument("--batch-size", type=int, default=256)
    parser.add_argument("--direct-mr", action="store_true")
    parser.add_argument("--show-factors", action="store_true")
    parser.add_argument("--output", type=Path, default=Path("fresh_spsp.json"))
    args = parser.parse_args()

    if args.count is not None:
        if not 1 <= args.count <= MAX_COUNT:
            parser.error(f"--count must be between 1 and {MAX_COUNT}")
        bases = first_primes(args.count)
        mode = {"count": args.count}
    else:
        if not 3 <= args.bound <= MAX_BOUND:
            parser.error(f"--bound must be between 3 and {MAX_BOUND}")
        bases = primes_below(args.bound)
        if not bases:
            parser.error("--bound must include at least base 2")
        if len(bases) > MAX_COUNT:
            parser.error(
                f"--bound selects {len(bases)} bases; maximum is {MAX_COUNT}"
            )
        mode = {"bound": args.bound}

    count = len(bases)
    if args.min_bits < 0:
        parser.error("--min-bits cannot be negative")
    if args.residue_attempts < 1 or args.search_span < 1 or args.block_size < 1:
        parser.error("search sizes must be positive")
    if args.workers < 1:
        parser.error("--workers must be positive")
    k2, k3 = choose_k_pair(count)
    seed = args.seed if args.seed is not None else secrets.randbits(128)
    rng = random.Random(seed)
    sieve_limit = args.sieve_limit
    if sieve_limit == 0:
        sieve_limit = 10_000 if count <= 40 else 100_000 if count <= 100 else 1_000_000
    if sieve_limit <= bases[-1]:
        small_sieve = []
    else:
        small_sieve = sieve_primes(sieve_limit, bases[-1])
    started = time.monotonic()

    print(f"[+] bases           : {count} primes, 2..{bases[-1]}")
    print(f"[+] k2, k3          : {k2}, {k3}")
    print(f"[+] seed             : {seed}")
    print(f"[+] sieve/workers    : {sieve_limit}, {args.workers}")

    found = None
    total_survivors = 0
    for attempt in range(1, args.residue_attempts + 1):
        residue, modulus = build_progression(bases, k2, k3, rng)
        start_t = first_t_for_bits(residue, modulus, k2, k3, args.min_bits)
        forbidden = forbidden_t_residues(
            residue, modulus, k2, k3, small_sieve
        )
        print(
            f"[+] residue attempt {attempt}: L={modulus.bit_length()} bits, "
            f"start t={start_t}"
        )

        candidates = sieved_t_values(
            start_t,
            args.search_span,
            args.block_size,
            forbidden,
        )
        found, tested = search_progression(
            residue,
            modulus,
            k2,
            k3,
            candidates,
            args.workers,
            args.batch_size,
        )
        total_survivors += tested
        if found:
            break

    if found is None:
        raise RuntimeError(
            "no prime triple found; increase --search-span or "
            "--residue-attempts, or choose another --seed"
        )

    t, p1, p2, p3 = found
    composite = p1 * p2 * p3
    factors = (p1, p2, p3)
    verify_certificate(composite, factors, bases, args.direct_mr)

    result: dict[str, object] = {
        **mode,
        "number_of_bases": count,
        "largest_base": bases[-1],
        "k2": k2,
        "k3": k3,
        "composite_bits": composite.bit_length(),
        "n": str(composite),
    }
    if args.show_factors:
        result.update({"p1": str(p1), "p2": str(p2), "p3": str(p3)})
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

    elapsed = time.monotonic() - started
    print(f"[+] found t          : {t}")
    print(f"[+] composite bits   : {composite.bit_length()}")
    print(f"[+] sieve survivors  : {total_survivors:,}")
    print("[+] Korselt/Arnault  : verified")
    if args.direct_mr:
        print(f"[+] direct MR        : passed all {count} bases")
    print(f"[+] elapsed          : {elapsed:.3f} seconds")
    print(f"[+] wrote            : {args.output}")


if __name__ == "__main__":
    main()
