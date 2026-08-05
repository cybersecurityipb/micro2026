# Prime Era

## Author
`Kae`

## Categories
Cryptography

## Description
Really? I can create my own RSA?

## Hint
1. Some composite numbers can pass probabilistic prime test.
2. Learn Francois Arnault's construction.

## Flag
```text
ITFest2026{thr33_pr1m3s_t0ld_0n3_str0ng_l13_[TEAM HASH]}
```

## Attachments
- `chall.py`

## Connection
 ```bash
  nc <host> 5000
```

## Solution
Generate carmichael number to pass 150 first primes (from Miller Rabin Test). The number should be created from 3 primes. Build phi and private key. Use it for decryption

## Deployment Notes
Keep private:
- `arnault.py`
- `solver.py`
