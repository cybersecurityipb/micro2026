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
ITFest26{nguY3n1us_st3Rn1us_p1us_p1us_4rch1v3_<dynamic>}
```

## Attachments
- `attachments/chall.sage`
- `service.py`

## Solution
Solve the Magic RSA gate first to unlock the full point archive. After that,
recover the elliptic-curve parameters from the public points, extract the
p-adic logs with `gift`, recover the hidden byte matrix using LLL, solve the
integer row combination for `target_coeffs`, and decrypt the AES ciphertext.

## Deployment Notes
The runtime service is Python-only. The Docker image starts it with:

```bash
python3 service.py
```

The service reads the dynamic flag from `GZCTF_FLAG`. If the variable is not
set, it uses this local fallback:

```text
ITFest26{nguY3n1us_st3Rn1us_p1us_p1us_4rch1v3_local}
```

The service loads `instance.json` by default. The Docker image copies
`private/instance.json` to `/app/instance.json`.

For local Docker deployment:

```bash
docker compose up --build
```

Then connect with:

```bash
nc localhost 5000
```

Generate the server-side instance before building the container if needed:

```bash
sage private/param.sage
```

This writes `private/instance.json`. Do not publish it because it contains
`target_x`, which is the AES key material.

For local testing without Docker:

```bash
export GZCTF_FLAG='ITFest26{nguY3n1us_st3Rn1us_p1us_p1us_4rch1v3_local}'
INSTANCE_PATH=private/instance.json python3 service.py
```

Keep private:
- `private/param.sage`
- `private/instance.json`
- `solve_local.sage`
