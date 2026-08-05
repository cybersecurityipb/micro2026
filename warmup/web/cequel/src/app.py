import os
import sqlite3
from flask import Flask, request, render_template, redirect, url_for, session

app = Flask(__name__)
app.secret_key = os.urandom(16)

DB_PATH = os.environ.get("DB_PATH", "/tmp/itfest26_babysqli.db")


def init_db():
    # selalu mulai dari state bersih setiap container start
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "CREATE TABLE users ("
        "id INTEGER PRIMARY KEY, "
        "username TEXT, "
        "password TEXT, "
        "is_admin INTEGER)"
    )
    # password admin di-random tiap start container -> gak bisa ditebak,
    # HARUS lewat SQL injection buat bypass login
    admin_password = os.urandom(12).hex()
    c.execute(
        "INSERT INTO users (username, password, is_admin) VALUES (?, ?, ?)",
        ("admin", admin_password, 1),
    )
    c.execute(
        "INSERT INTO users (username, password, is_admin) VALUES (?, ?, ?)",
        ("guest", "guest123", 0),
    )
    conn.commit()
    conn.close()


@app.route("/")
def index():
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()

        # VULNERABLE: string formatting langsung ke query SQL
        query = (
            "SELECT id, username, is_admin FROM users "
            f"WHERE username = '{username}' AND password = '{password}'"
        )
        try:
            c.execute(query)
            row = c.fetchone()
        except sqlite3.Error:
            row = None
        conn.close()

        if row:
            session["user_id"] = row[0]
            session["username"] = row[1]
            session["is_admin"] = row[2]
            return redirect(url_for("dashboard"))
        else:
            error = "Invalid username or password."

    return render_template("login.html", error=error)


@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("login"))

    flag = None
    if session.get("is_admin"):
        flag = os.environ.get(
            "GZCTF_FLAG",
            "ITFest26{this_is_a_placeholder_flag_set_GZCTF_FLAG_env}",
        )

    return render_template(
        "dashboard.html",
        username=session.get("username"),
        is_admin=session.get("is_admin"),
        flag=flag,
    )


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
