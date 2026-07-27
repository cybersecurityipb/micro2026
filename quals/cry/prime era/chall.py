FLAG = 'ITFest26{????????????????????????????????????}'

def generate(n):
    basis = [True] * n
    for i in range(3, int(n**0.5)+1, 2):
        if basis[i]:
            basis[i*i::2*i] = [False]*((n-i*i-1)//(2*i)+1)
    return [2] + [i for i in range(3, n, 2) if basis[i]]

def fermats_nighmare(n, b):
    basis = generate_basis(b)
    if n == 2 or n == 3:
        return True

    if n % 2 == 0:
        return False

    r, s = 0, n - 1
    while s % 2 == 0:
        r += 1
        s //= 2
    for b in basis:
        x = pow(b, s, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    return True

def durr_little_window(a, p):
    if p < 1 or a < 1:
        return "[*] Error: No no ya."
    if p.bit_length() <= 512:
        return "[*] Error: Try bigger bruh."
    if p.bit_length() > 1024:
        return "[*] Error: Try smaller bruh."
    if not miller_rabin(p, 100):
        return "[*] Error: Nope, try again."
    if p < a:
        return "[*] Error: Nice Try."
    x = pow(a, p-1, p)
    return f"[*] Success: Cool, now here's your byte flag: {FLAG[:x]}"


class Challenge():
    def __init__(self):
        self.before_input = "Oh Mr. Darcy, send me your primes!\n"

    def challenge(self, your_input):
        if not 'prime' in your_input or not 'base' in your_input:
            return {"error": "Please send a prime and a base to the server."}

        p = your_input['prime']
        a = your_input['base']
        return {"Response": durr_little_window(a, p)}


if __name__ == "__main__":
    challenge = Challenge()

    print(challenge.before_input)

    try:
        p = int(input("prime: "))
        a = int(input("base: "))
    except ValueError:
        print("Prime dan base harus berupa bilangan bulat.")
        raise SystemExit(1)

    result = challenge.challenge({
        "prime": p,
        "base": a
    })

    print(result)
