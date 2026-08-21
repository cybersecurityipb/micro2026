# OSCORP Intended Solver

Run:

```bash
python3 solve.py http://127.0.0.1:8086 rockyou.txt
python3 solve.py http://chall.itfestmicroipb.web.id:PORT rockyou.txt
```

Default path:

1. Register a fresh user (always created with role `intern`).
2. Crack the `token` cookie's HS256 signing secret against rockyou.txt
   (`greengoblin`).
3. Forge an admin token (`"role":"admin"`).
4. Open the approved "Project GOBLIN" and read the dynamic flag from its
   description.
