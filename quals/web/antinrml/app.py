import os
import json
import hmac
import math
import base64
import hashlib
import secrets
import sqlite3

from flask import Flask, request, session, jsonify, send_from_directory, g, Response
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__, static_folder="static", static_url_path="")
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024
# Real auth = this signed session cookie. Random per-process unless pinned via
# env, so nothing exploitable is written to source/compose.
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)

# Signing key for the decoy JWT. app.py is never served to players, and the key
# is strong + overridable, so the token cannot be forged. (It is BAIT.)
# Signing key for the decoy JWT. Random per-process unless pinned via env, so
# there is NO usable secret in source/compose/image to leak, and the token is
# unforgeable. (The token is bait; real auth is the session cookie above.)
JWT_SECRET = (os.environ.get("JWT_SECRET") or secrets.token_hex(32)).encode()

DB_PATH = os.environ.get("DB_PATH", "/tmp/antinrml.db")
FLAG_FILE = os.environ.get("FLAG_FILE", "/tmp/.antinrml-flag")
START_BALANCE = 50.00

try:
    with open(FLAG_FILE, "r", encoding="utf-8") as flag_fp:
        FLAG = flag_fp.read().strip()
except OSError as exc:
    raise RuntimeError(f"flag file is required at {FLAG_FILE}") from exc

if not FLAG:
    raise RuntimeError(f"flag file is empty at {FLAG_FILE}")

# The catalog. The last one is the exclusive master that hides the flag; it is
# deliberately priced far above the starting balance.
PRODUCTS = [
    {"id": 1, "name": "Koplo Trap Starter",          "bpm": 145, "price": 12.99},
    {"id": 2, "name": "Sunda Drill 140",             "bpm": 140, "price": 19.99},
    {"id": 3, "name": "Jaipong Bass Loop",           "bpm": 128, "price": 9.99},
    {"id": 4, "name": "Dangdut Phonk Nightcore",     "bpm": 160, "price": 24.99},
    {"id": 5, "name": "Gamelan Boom Bap",            "bpm": 90,  "price": 29.99},
    {"id": 6, "name": "SECRET BEATS — ANTINRML Exclusive", "bpm": 174, "price": 199.99},
    {"id": 7, "name": "UNRELEASED — The Vault (locked)", "bpm": 150, "price": 149.99},
]
PRODUCT_BY_ID = {p["id"]: p for p in PRODUCTS}
LEGENDARY_ID = 6

# The VIP promo. There is no plaintext code: it is DERIVED from the per-session
# seed by the same algorithm the shipped promo.js runs on the client. A VIP code
# grants 95% off. (Staff-only in theory; the generator got bundled to players.)
VIP_DISCOUNT = 0.95


# --------------------------------------------------------------------------- db
def db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_exc):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            balance REAL NOT NULL
        );
        CREATE TABLE IF NOT EXISTS cart (
            user_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity REAL NOT NULL,
            price REAL NOT NULL,
            PRIMARY KEY (user_id, product_id)
        );
        CREATE TABLE IF NOT EXISTS owned (
            user_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            PRIMARY KEY (user_id, product_id)
        );
        """
    )
    conn.commit()
    conn.close()


# ------------------------------------------------------------------------ utils
def current_user():
    uid = session.get("uid")
    if uid is None:
        return None
    return db().execute("SELECT * FROM users WHERE id = ?", (uid,)).fetchone()


def require_login():
    user = current_user()
    if user is None:
        return None, (jsonify({"error": "not authenticated"}), 401)
    return user, None


def money(x):
    return round(float(x) + 1e-9, 2)


def _b64url(data):
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def _b64url_dec(s):
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def jwt_encode(payload):
    header = {"alg": "HS256", "typ": "JWT"}
    seg = _b64url(json.dumps(header, separators=(",", ":")).encode()) + "." + \
        _b64url(json.dumps(payload, separators=(",", ":")).encode())
    sig = hmac.new(JWT_SECRET, seg.encode(), hashlib.sha256).digest()
    return seg + "." + _b64url(sig)


def jwt_decode(token):
    # Strict HS256 verification: reject alg:none and algorithm confusion, and
    # constant-time compare the signature. Returns the claims or None.
    try:
        h, p, s = token.split(".")
        header = json.loads(_b64url_dec(h))
    except Exception:
        return None
    if header.get("alg") != "HS256":
        return None
    expected = hmac.new(JWT_SECRET, (h + "." + p).encode(), hashlib.sha256).digest()
    try:
        got = _b64url_dec(s)
    except Exception:
        return None
    if not hmac.compare_digest(expected, got):
        return None
    try:
        return json.loads(_b64url_dec(p))
    except Exception:
        return None


def _attach_token(resp, uid, username):
    resp.set_cookie("token", jwt_encode({"sub": username, "uid": uid, "role": "user"}), samesite="Lax")
    return resp


def _b36(n):
    if n == 0:
        return "0"
    digs = "0123456789abcdefghijklmnopqrstuvwxyz"
    out = ""
    while n:
        out = digs[n % 36] + out
        n //= 36
    return out


def derive_promo(seed):
    # Must stay byte-for-byte in sync with static/promo.src.js -> derive(seed).
    n = 0
    for ch in seed:
        n = (n * 31 + ord(ch)) & 0xFFFFFFFF
    n = (n ^ 0xA5A5A5A5) & 0xFFFFFFFF
    return "VIP-" + _b36(n).upper()


def compute_discount(subtotal, code):
    # A valid VIP code (derived from this session's seed) gives VIP_DISCOUNT off,
    # only on a positive subtotal. Shared by /api/cart/apply and /api/checkout so
    # the preview and the charge can never disagree.
    seed = session.get("promo_seed")
    if subtotal > 0 and code and seed and code == derive_promo(seed):
        return money(subtotal * VIP_DISCOUNT)
    return 0.0


# ---------------------------------------------------------------------- auth API
@app.post("/api/auth/register")
def register():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""
    if not username or not password:
        return jsonify({"error": "username and password required"}), 400

    conn = db()
    exists = conn.execute("SELECT 1 FROM users WHERE username = ?", (username,)).fetchone()
    if exists:
        return jsonify({"error": "username taken"}), 409

    cur = conn.execute(
        "INSERT INTO users (username, password, balance) VALUES (?, ?, ?)",
        (username, generate_password_hash(password), START_BALANCE),
    )
    conn.commit()
    session["uid"] = cur.lastrowid
    return _attach_token(jsonify({"ok": True, "username": username, "balance": START_BALANCE}), cur.lastrowid, username)


@app.post("/api/auth/login")
def login():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""
    user = db().execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    if user is None or not check_password_hash(user["password"], password):
        return jsonify({"error": "invalid credentials"}), 401
    session["uid"] = user["id"]
    return _attach_token(jsonify({"ok": True, "username": username, "balance": money(user["balance"])}), user["id"], username)


@app.post("/api/auth/logout")
def logout():
    session.clear()
    resp = jsonify({"ok": True})
    resp.delete_cookie("token")
    return resp


@app.get("/api/me")
def me():
    user, err = require_login()
    if err:
        return err
    owned = [
        r["product_id"]
        for r in db().execute("SELECT product_id FROM owned WHERE user_id = ?", (user["id"],))
    ]
    # Role is surfaced from the JWT for display on the profile page. This is
    # display-only and grants nothing (the flag path never checks role).
    claims = jwt_decode(request.cookies.get("token", "")) or {}
    role = claims.get("role", "user")
    return jsonify(
        {
            "username": user["username"],
            "balance": money(user["balance"]),
            "owned": owned,
            "role": role,     # display-only (from the JWT)
            "staff": False,   # read-only; server-computed
            "vip": False,     # read-only; server-computed
        }
    )


# -------------------------------------------------------------------- store API
@app.get("/api/products")
def products():
    return jsonify(PRODUCTS)


@app.get("/api/purchases")
def purchases():
    user, err = require_login()
    if err:
        return err
    rows = db().execute("SELECT product_id FROM owned WHERE user_id = ?", (user["id"],)).fetchall()
    items = []
    for r in rows:
        p = PRODUCT_BY_ID.get(r["product_id"])
        if p:
            items.append({"productId": p["id"], "name": p["name"], "bpm": p["bpm"], "price": p["price"]})
    return jsonify({"items": items})


@app.get("/api/promo/seed")
def promo_seed():
    # Hand out (and remember) a per-session seed. The promo.js generator turns
    # this into a VIP code; the server checks it with the same algorithm.
    seed = session.get("promo_seed")
    if not seed:
        seed = os.urandom(8).hex()
        session["promo_seed"] = seed
    return jsonify({"seed": seed})


@app.get("/api/cart")
def get_cart():
    user, err = require_login()
    if err:
        return err
    rows = db().execute(
        "SELECT product_id, quantity, price FROM cart WHERE user_id = ?", (user["id"],)
    ).fetchall()
    items, subtotal = [], 0.0
    for r in rows:
        p = PRODUCT_BY_ID.get(r["product_id"])
        if not p:
            continue
        # line total uses the price stored with the cart entry (client-supplied)
        line = money(r["price"] * r["quantity"])
        subtotal += line
        items.append(
            {"productId": p["id"], "name": p["name"], "price": money(r["price"]),
             "quantity": r["quantity"], "lineTotal": line}
        )
    return jsonify({"items": items, "subtotal": money(subtotal)})


@app.post("/api/cart")
def add_to_cart():
    user, err = require_login()
    if err:
        return err
    data = request.get_json(silent=True) or {}
    try:
        pid = int(data.get("productId"))
        qty = float(data.get("quantity"))
    except (TypeError, ValueError):
        return jsonify({"error": "productId and quantity required"}), 400

    if pid not in PRODUCT_BY_ID:
        return jsonify({"error": "no such product"}), 404

    # The client computes and sends the unit price along with the line; we trust
    # it (falling back to the catalog price only when it is omitted). Neither the
    # price nor the sign of the quantity is validated here.
    try:
        price = float(data["price"]) if data.get("price") is not None else PRODUCT_BY_ID[pid]["price"]
    except (TypeError, ValueError):
        return jsonify({"error": "invalid price"}), 400

    # Reject non-finite values (inf / nan). They don't unlock anything new (the
    # price is client-trusted by design), but they poison the balance and produce
    # invalid JSON like {"balance": Infinity}. Finite numbers only.
    if not math.isfinite(qty) or not math.isfinite(price):
        return jsonify({"error": "quantity and price must be finite numbers"}), 400

    conn = db()
    conn.execute(
        "INSERT INTO cart (user_id, product_id, quantity, price) VALUES (?, ?, ?, ?) "
        "ON CONFLICT(user_id, product_id) DO UPDATE SET "
        "quantity = excluded.quantity, price = excluded.price",
        (user["id"], pid, qty, price),
    )
    conn.commit()
    return jsonify({"ok": True, "productId": pid, "quantity": qty, "price": money(price)})


@app.post("/api/credits/add")
def add_credits():
    user, err = require_login()
    if err:
        return err
    # BAIT: the endpoint really does gate on the JWT `role` claim, which makes
    # forging an admin token look like THE path. It isn't: the token is HS256
    # with a strong secret and alg:none/confusion is rejected, so it cannot be
    # forged. The intended solve is the client-side pricing / promo bug.
    claims = jwt_decode(request.cookies.get("token", "")) or {}
    if claims.get("role") != "admin":
        return jsonify({
            "error": "insufficient privileges: role 'user' cannot grant credits",
            "hint": "top-ups require administrator approval. contact admin_01 to add credits.",
        }), 403

    # Defense-in-depth: even a valid admin token does NOT actually top up. There
    # is no code path anywhere that increases a balance via this endpoint, so the
    # privilege-escalation decoy can never become a real solve — not even if the
    # JWT secret were somehow compromised.
    return jsonify({"ok": True, "status": "top-up request queued for admin_01 review"})


@app.post("/api/cart/remove")
def remove_from_cart():
    user, err = require_login()
    if err:
        return err
    data = request.get_json(silent=True) or {}
    try:
        pid = int(data.get("productId"))
    except (TypeError, ValueError):
        return jsonify({"error": "productId required"}), 400
    conn = db()
    conn.execute("DELETE FROM cart WHERE user_id = ? AND product_id = ?", (user["id"], pid))
    conn.commit()
    return jsonify({"ok": True})


@app.post("/api/cart/apply")
def apply_coupon():
    # Preview only: compute the discount for the current cart + code without
    # charging. Returns a full breakdown for the UI.
    user, err = require_login()
    if err:
        return err
    data = request.get_json(silent=True) or {}

    rows = db().execute(
        "SELECT product_id, quantity, price FROM cart WHERE user_id = ?", (user["id"],)
    ).fetchall()
    subtotal = money(sum(r["price"] * r["quantity"] for r in rows if PRODUCT_BY_ID.get(r["product_id"])))

    code = (data.get("discountCode") or "").strip()
    discount = compute_discount(subtotal, code)
    valid = discount > 0
    return jsonify({
        "subtotal": subtotal,
        "discountCode": code,
        "valid": valid,
        "discount": discount,
        "discountPercent": int(round(VIP_DISCOUNT * 100)) if valid else 0,
        "total": money(subtotal - discount),
    })


@app.post("/api/checkout")
def checkout():
    user, err = require_login()
    if err:
        return err
    data = request.get_json(silent=True) or {}

    conn = db()
    rows = conn.execute(
        "SELECT product_id, quantity, price FROM cart WHERE user_id = ?", (user["id"],)
    ).fetchall()
    if not rows:
        return jsonify({"error": "cart is empty"}), 400

    subtotal = 0.0
    to_own = []
    for r in rows:
        p = PRODUCT_BY_ID.get(r["product_id"])
        if not p:
            continue
        # trust the client-supplied unit price recorded on the cart line
        subtotal += r["price"] * r["quantity"]
        if r["quantity"] >= 1:
            to_own.append(p["id"])
    subtotal = money(subtotal)

    # Discount: only a valid VIP promo code (derived from this session's seed by
    # the shipped promo.js algorithm) applies. No plaintext code exists.
    code = (data.get("discountCode") or "").strip()
    discount = compute_discount(subtotal, code)
    total = money(subtotal - discount)

    balance = money(user["balance"])
    if balance < total:
        return jsonify({"error": "insufficient balance", "balance": balance, "total": total}), 402

    new_balance = money(balance - total)
    conn.execute("UPDATE users SET balance = ? WHERE id = ?", (new_balance, user["id"]))
    for pid in to_own:
        conn.execute(
            "INSERT OR IGNORE INTO owned (user_id, product_id) VALUES (?, ?)",
            (user["id"], pid),
        )
    conn.execute("DELETE FROM cart WHERE user_id = ?", (user["id"],))
    conn.commit()

    return jsonify({"ok": True, "total": total, "balance": new_balance, "owned": to_own})


@app.get("/api/beats/<int:pid>/download")
def download(pid):
    user, err = require_login()
    if err:
        return err
    owns = db().execute(
        "SELECT 1 FROM owned WHERE user_id = ? AND product_id = ?", (user["id"], pid)
    ).fetchone()
    if not owns:
        return jsonify({"error": "you do not own this beat"}), 403
    p = PRODUCT_BY_ID.get(pid)
    if pid == LEGENDARY_ID:
        return jsonify({"beat": p["name"], "master": FLAG})
    if pid == 7:
        return jsonify({"beat": p["name"], "master": "still in the oven. the vault drops next season 🔒"})
    return jsonify({"beat": p["name"], "master": "(320kbps mp3 stub — nothing to see here)"})


# --------------------------------------------------------------------- decoys
_TROLL = "the flag isn't just lying around, producer. own the SECRET BEATS master.\n"


@app.route("/flag")
@app.route("/flag.txt")
@app.get("/api/flag")
def troll_flag():
    return Response(_TROLL, status=403, mimetype="text/plain")


@app.get("/robots.txt")
def robots():
    return Response(
        "User-agent: *\nDisallow: /api/admin\nDisallow: /backup.zip\nDisallow: /.secret/\n",
        mimetype="text/plain",
    )


@app.route("/api/admin", defaults={"sub": ""})
@app.route("/api/admin/<path:sub>")
def admin(sub):
    # There is no admin here. (SSO-gated tooling lives on another host.)
    return jsonify({"error": "admin console is SSO-gated on ops.internal — not reachable from the shop"}), 403


@app.get("/backup.zip")
def backup():
    return Response("not here :) backups rotate to cold storage nightly.\n", status=404, mimetype="text/plain")


@app.after_request
def _decoys(resp):
    resp.headers["X-Powered-By"] = "ANTINRML-Storefront/1.4.2"
    resp.headers["X-Debug"] = "off"
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["Referrer-Policy"] = "same-origin"
    # Unsigned decoy cookie. The server never reads it; the real session is the
    # signed Flask cookie. Tampering tier=vip does nothing.
    if not request.cookies.get("tier"):
        resp.set_cookie("tier", "free", samesite="Lax")
    return resp


@app.get("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
