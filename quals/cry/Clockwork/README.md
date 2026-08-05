# Clockwork

## Author
`Kae`

## Categories
Cryptography

## Description
Every signature is unique, but the backup signer keeps the same rhythm after boot. Help me study these samples, separate the noise, and recover something.

## Hint
1. The clock changes on every tick, but part of its mechanism remains fixed after boot.
2. Four samples share the same upper 128 bits of their nonces. Subtract a reference sample, treat the nonce differences as bounded values, and formulate a Hidden Number Problem. Not every sample belongs in the lattice.

## Flag
```text
ITFest2026{h4lf_th3_n0nc3_stuck_0n_th3_s4m3_tick_[TEAM HASH]}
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
