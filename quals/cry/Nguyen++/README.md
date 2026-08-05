# Nguyen++

## Author
`ji4xuu`

## Categories
Cryptography

## Description
RSA? EC? RSA & EC? Good old days.

## Hint
1. The archive lets you choose the RSA parameters.
2. The curve is not defined over a field.
3. Multiplying by `gift` sends the useful points close to infinity.
4. Near infinity, the group law becomes much more linear.
5. The hidden byte matrix is recoverable with a Nguyen-Stern style lattice attack.

## Flag
```text
ITFest26{nguY3n1us_st3Rn1us_p1us_p1us_4rch1v3_[TEAM_HASH]}
```

## Attachments
- `attachments/chall.sage`
- `service.py`

## Connection
 ```bash
  nc <host> 5000
```

## Solution
Solve the Magic RSA gate first to unlock the full point archive. After that,
recover the elliptic-curve parameters from the public points, extract the
p-adic logs with `gift`, recover the hidden byte matrix using LLL, solve the
integer row combination for `target_coeffs`, and decrypt the AES ciphertext.

## Deployment Notes
Keep private:
- `private/param.sage`
- `private/instance.json`
- `solve_local.sage`
