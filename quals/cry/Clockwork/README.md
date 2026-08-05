# Clockwork

## Author
`Kae`

## Description
Every signature is unique, but the backup signer keeps the same rhythm after boot. Help me study these samples, separate the noise, and recover something.

## Release
- chall.py

## Flag
`ITFest2026{h4lf_th3_n0nc3_stuck_0n_th3_s4m3_tick}`

===============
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
- `solver.py`
