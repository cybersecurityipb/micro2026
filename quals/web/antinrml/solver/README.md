# ANTINRML Intended Solver

Run:

```bash
python3 solve.py http://127.0.0.1:8087
python3 solve.py http://chall.itfestmicroipb.web.id:PORT
```

Default path:

1. Register a fresh user.
2. Fetch `/api/products` and find `SECRET BEATS`.
3. Fetch `/api/promo/seed`.
4. Reimplement the bundled promo derivation logic and get a valid `VIP-*` code.
5. Add the expensive beat with the catalog price.
6. Checkout with the VIP code, reducing the price by 95%.
7. Download `/api/beats/<id>/download` to read the dynamic flag.

Organizer smoke-test shortcut:

```bash
python3 solve.py http://127.0.0.1:8087 --free-price
```

That shortcut demonstrates the cart price trust bug directly by sending
`price=0`.
