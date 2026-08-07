from flask import Flask, render_template, request, Response, make_response
import os
import hashlib
import requests
from urllib.parse import urlparse

app = Flask(__name__)

# GZCTF injects the per-team flag via GZCTF_FLAG. Fall back to FLAG (local
# docker-compose testing) and finally a dummy value so the app never crashes
# if neither is set.
FLAG = os.environ.get("GZCTF_FLAG") or os.environ.get("FLAG", "ITFest2026{dummy}")
ADMIN_TOKEN = os.environ.get("ADMIN_TOKEN", "changeme")

# CSRF token dibutuhkan untuk mengambil flag. Nilainya HANYA muncul di
# /admin/dashboard, dan halaman itu hanya bisa dibaca jika request membawa
# cookie admin_session yang valid (httpOnly -> hanya bisa dibaca lewat fetch
# same-origin dari konteks admin, mis. lewat XSS).
CSRF = hashlib.md5(("csrf|" + ADMIN_TOKEN).encode()).hexdigest()

# CSP diperketat dibanding versi lama:
#  - frame-src 'none'      -> mematikan trik <iframe srcdoc> versi lama
#  - connect-src 'self'    -> fetch/XHR/beacon ke luar diblok (exfil harus navigasi)
#  - trusted-types notePolicy -> attacker tidak bisa bikin policy sendiri
CSP = (
    "default-src 'self'; "
    "script-src 'self' 'unsafe-inline'; "
    "style-src 'self' 'unsafe-inline'; "
    "img-src 'self'; "
    "connect-src 'self'; "
    "frame-src 'none'; "
    "base-uri 'none'; "
    "require-trusted-types-for 'script'; "
    "trusted-types notePolicy;"
)

# Dalam satu container GZCTF, bot jalan sebagai proses tetangga di
# 127.0.0.1, bukan hostname docker-compose "web"/"bot" lagi.
SELF_HOST = os.environ.get("SELF_HOST", "127.0.0.1:5000")


def is_admin(req):
    return req.cookies.get('admin_session') == ADMIN_TOKEN


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/view')
def view():
    # Catatan direfleksikan client-side ke innerHTML lewat Trusted Types.
    resp = make_response(render_template('view.html'))
    resp.headers['Content-Security-Policy'] = CSP
    return resp


@app.route('/admin/dashboard')
def admin_dashboard():
    # Hanya admin (cookie valid) yang bisa melihat CSRF token di sini.
    if not is_admin(request):
        return Response("Forbidden", status=403)
    resp = make_response(render_template('dashboard.html', csrf=CSRF))
    resp.headers['Content-Security-Policy'] = CSP
    return resp


@app.route('/admin/flag', methods=['POST'])
def admin_flag():
    # Butuh DUA hal: cookie admin_session valid + CSRF token yang benar.
    if not is_admin(request):
        return Response("Forbidden", status=403)
    if request.form.get('csrf') != CSRF:
        return Response("Bad CSRF token", status=403)
    return Response(FLAG, mimetype='text/plain')


@app.route('/report', methods=['GET', 'POST'])
def report():
    if request.method == 'POST':
        url = request.form.get('url')
        if not url or not url.startswith('http'):
            return "Invalid URL", 400

        try:
            parsed = urlparse(url)
            if parsed.hostname in ['localhost', '127.0.0.1', '0.0.0.0']:
                url = parsed._replace(netloc=SELF_HOST).geturl()
        except Exception:
            pass

        try:
            bot_url = os.environ.get('BOT_URL', 'http://127.0.0.1:3000/visit')
            r = requests.post(bot_url, json={'url': url}, timeout=5)
            if r.status_code == 200:
                return render_template('report.html', msg="Admin will review your note shortly.")
            return render_template('report.html', msg=f"Admin bot rejected the URL: {r.text}")
        except Exception:
            return render_template('report.html', msg="Failed to contact admin bot.")

    return render_template('report.html')


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
