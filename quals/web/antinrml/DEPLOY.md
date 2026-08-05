# ANTINRML v1 — deploy notes (organizer)

## Flag

```
ITFEST26{7h4nk_y0u_4_buy1ng_m3_50m3_b34tz}
```

Set via the `FLAG` env var in [`docker-compose.yml`](docker-compose.yml). Keep this
file (and the repo) **private** — it names the flag.

---

Self-contained & dockerized. **What you deploy here is exactly what players get** —
there is no separate source/solution folder, so nothing looks "missing". The
JavaScript is intentionally obfuscated (part of the challenge); readable sources /
writeup live in the separate *full* package, not here.

## Deploy

Requirements: **Docker + Docker Compose**.

1. The flag is set in [`docker-compose.yml`](docker-compose.yml) → `FLAG:`.
2. (Optional) change the host port (`8087` on the left of `8087:5000`).
3. Bring it up:

```bash
docker compose up -d --build
```

Players hit: `http://<SERVER_IP>:8087/`

Stop / update:

```bash
docker compose down
docker compose up -d --build
```

## Good to know

- **Flag** comes from the `FLAG` env var — never baked into the code.
- **Secrets** (`SECRET_KEY`, `JWT_SECRET`) are generated random at each start, so
  nothing exploitable ships in the files.
- **Database** is SQLite in `/tmp` (ephemeral): resets on every restart, wiping
  all player accounts — expected for a CTF box.
- **Server** is gunicorn with **1 worker + 8 threads**. One worker keeps the
  random secrets and the SQLite state consistent.

## Scaling (only if you expect heavy load)

More than one worker means the per-process random secrets would differ between
workers and log users out. If you must scale, **pin** the secrets so every worker
shares them, then raise the worker count:

```yaml
    environment:
      FLAG: "ITFEST26{...}"
      SECRET_KEY: "<paste a long random hex string>"
      JWT_SECRET: "<paste another long random hex string>"
```

```dockerfile
CMD ["gunicorn", "-w", "4", "--threads", "4", "-b", "0.0.0.0:5000", "app:app"]
```

Generate a secret with: `python -c "import secrets; print(secrets.token_hex(32))"`.

## Health

The compose file includes a healthcheck hitting `/api/products`. Check with
`docker compose ps`.
