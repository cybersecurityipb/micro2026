const express = require("express");
const jwt = require("jsonwebtoken");
const cookieParser = require("cookie-parser");
const crypto = require("crypto");
const fs = require("fs");
const { DatabaseSync } = require("node:sqlite");

// The vulnerability: a weak HMAC signing secret that is present in rockyou.txt.
const SECRET = process.env.JWT_SECRET || "greengoblin";
function readFlag() {
  const flagFile = process.env.FLAG_FILE;
  if (!flagFile) throw new Error("FLAG_FILE is not set");

  const flag = fs.readFileSync(flagFile, "utf8").trim();
  if (!flag) throw new Error("dynamic flag file is empty");
  return flag;
}
const FLAG = readFlag();
const DB_PATH = process.env.DB_PATH || "/tmp/oscorp.db";

const db = new DatabaseSync(DB_PATH);
db.exec(`
  CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    password_hash TEXT NOT NULL,
    salt TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'intern'
  );
  CREATE TABLE IF NOT EXISTS projects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    owner TEXT NOT NULL,
    name TEXT NOT NULL,
    description TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'waiting',
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
  );
`);

function hashPassword(pw, salt) {
  return crypto.scryptSync(pw, salt, 64).toString("hex");
}

function seed() {
  const admin = db.prepare("SELECT id FROM users WHERE username = ?").get("norman.osborn");
  if (!admin) {
    const salt = crypto.randomBytes(16).toString("hex");
    const randomPw = crypto.randomBytes(24).toString("hex");
    db.prepare(
      "INSERT INTO users (username, name, password_hash, salt, role) VALUES (?,?,?,?,?)"
    ).run("norman.osborn", "Norman Osborn", hashPassword(randomPw, salt), salt, "admin");
  }
  const proj = db
    .prepare("SELECT id FROM projects WHERE owner = ? AND name = ?")
    .get("norman.osborn", "Project GOBLIN");
  if (!proj) {
    db.prepare(
      "INSERT INTO projects (owner, name, description, status) VALUES (?,?,?,?)"
    ).run(
      "norman.osborn",
      "Project GOBLIN",
      "Goblin Formula GL-42 — classified performance-enhancement serum.\n\n" +
        "Trial subject 0x00: stable. Side effects: increased aggression.\n\n" +
        "Vault access code: " + FLAG,
      "approved"
    );
  }
}
seed();

// The flag is baked into the seeded project at startup; drop it from the env.
delete process.env.GZCTF_FLAG;
delete process.env.FLAG;
delete process.env.FLAG_FILE;

const app = express();
app.use(express.urlencoded({ extended: false }));
app.use(cookieParser());

function currentUser(req) {
  const token = req.cookies.token;
  if (!token) return null;
  try {
    return jwt.verify(token, SECRET, { algorithms: ["HS256"] });
  } catch (err) {
    return null;
  }
}

const STYLE = `
  :root { color-scheme: dark; }
  * { box-sizing: border-box; }
  body { margin: 0; min-height: 100vh; display: grid; place-items: center;
    font-family: 'Segoe UI', system-ui, sans-serif;
    background: radial-gradient(circle at 50% 0%, #14301c, #060d08 60%);
    color: #d7e8dc; }
  .card { width: min(92vw, 560px); background: rgba(10,26,14,.75);
    border: 1px solid rgba(80,200,120,.28); border-radius: 18px;
    padding: 40px 44px; box-shadow: 0 20px 60px rgba(0,0,0,.55); }
  .logo { font-size: 1.6rem; letter-spacing: 4px; color: #6ee7a0; margin: 0;
    text-transform: uppercase; }
  .sub { color: #8fb89b; font-size: .85rem; margin: 2px 0 28px; letter-spacing: 1px; }
  h2 { color: #eaf7ee; font-size: 1.05rem; margin: 26px 0 8px; letter-spacing: 1px; }
  label { display: block; font-size: .8rem; color: #9cc4a8; margin: 14px 0 6px;
    text-transform: uppercase; letter-spacing: 1px; }
  input, textarea { width: 100%; padding: 11px 12px; border-radius: 9px; border: 1px solid
    rgba(80,200,120,.3); background: rgba(4,12,7,.8); color: #e2f5e7;
    font-size: .95rem; font-family: inherit; }
  textarea { min-height: 90px; resize: vertical; }
  button { width: 100%; margin-top: 22px; padding: 12px; border: 0; border-radius: 9px;
    background: #2f8f52; color: #fff; font-size: .95rem; letter-spacing: 1px;
    cursor: pointer; font-weight: 600; }
  button:hover { background: #267a44; }
  button.small { width: auto; display: inline-block; margin: 4px 4px 0 0;
    padding: 6px 12px; font-size: .8rem; }
  button.danger { background: #7a2b2b; }
  a { color: #6ee7a0; }
  .hint { margin-top: 22px; padding: 12px 14px; border-radius: 9px;
    background: rgba(110,231,160,.06); border: 1px dashed rgba(110,231,160,.35);
    font-size: .82rem; color: #9cc4a8; }
  .error { margin-top: 16px; padding: 10px 12px; border-radius: 8px;
    background: rgba(200,60,60,.12); border: 1px solid rgba(220,90,90,.4);
    color: #f0a6a6; font-size: .85rem; }
  .row { display: flex; justify-content: space-between; margin: 8px 0; }
  .k { color: #8fb89b; } .v { color: #e2f5e7; }
  .flag { margin-top: 22px; padding: 18px; border-radius: 10px; text-align: center;
    background: rgba(0,0,0,.5); border: 1px solid #6ee7a0; color: #6ee7a0;
    font-family: ui-monospace, monospace; font-size: 1.05rem; word-break: break-all; }
  .proj { padding: 14px; border-radius: 10px; background: rgba(4,12,7,.5);
    border: 1px solid rgba(80,200,120,.22); margin: 10px 0; }
  .proj .pn { color: #eaf7ee; font-weight: 600; }
  .proj .pm { color: #8fb89b; font-size: .82rem; }
  .badge { display: inline-block; font-size: .7rem; padding: 2px 8px; border-radius: 20px;
    letter-spacing: 1px; text-transform: uppercase; }
  .badge.waiting { background: rgba(220,180,60,.15); color: #e0c46a;
    border: 1px solid rgba(220,180,60,.4); }
  .badge.approved { background: rgba(110,231,160,.15); color: #6ee7a0;
    border: 1px solid rgba(110,231,160,.4); }
  .desc { margin-top: 16px; padding: 14px; border-radius: 10px; white-space: pre-wrap;
    background: rgba(4,12,7,.6); border: 1px solid rgba(80,200,120,.2);
    color: #d7e8dc; font-size: .9rem; }
  code { font-family: ui-monospace, monospace; background: rgba(0,0,0,.4);
    padding: 1px 6px; border-radius: 5px; }
  .nav { font-size: .85rem; margin-bottom: 6px; }
`;

function page(title, body) {
  return `<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${title}</title><style>${STYLE}</style></head>
<body><div class="card">
<p class="logo">OSCORP</p>
<p class="sub">Employee Access Portal</p>
${body}
</div></body></html>`;
}

function esc(s) {
  return String(s).replace(/[&<>"']/g, (c) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  }[c]));
}

// ---------------------------------------------------------------------------
// Landing
// ---------------------------------------------------------------------------
const LANDING_STYLE = `
  :root { color-scheme: dark; }
  * { box-sizing: border-box; }
  body { margin: 0; min-height: 100vh; font-family: 'Segoe UI', system-ui, sans-serif;
    background: radial-gradient(circle at 50% -10%, #1c4a2a, #060d08 55%);
    color: #d7e8dc; }
  .top { display: flex; justify-content: space-between; align-items: center;
    padding: 22px 6vw; }
  .brand { font-size: 1.4rem; letter-spacing: 6px; color: #6ee7a0;
    text-transform: uppercase; font-weight: 700; }
  .top a.btn { text-decoration: none; }
  .btn { display: inline-block; padding: 11px 24px; border-radius: 9px;
    background: #2f8f52; color: #fff; font-size: .9rem; letter-spacing: 1px;
    font-weight: 600; cursor: pointer; border: 0; }
  .btn:hover { background: #267a44; }
  .hero { padding: 8vh 6vw 4vh; max-width: 900px; }
  .hero h1 { font-size: clamp(2rem, 5vw, 3.4rem); margin: 0 0 14px;
    line-height: 1.1; color: #eaf7ee; }
  .hero .accent { color: #6ee7a0; }
  .hero p { color: #9cc4a8; font-size: 1.05rem; max-width: 640px; line-height: 1.6; }
  .divs { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    gap: 18px; padding: 2vh 6vw; max-width: 1100px; }
  .div { background: rgba(10,26,14,.6); border: 1px solid rgba(80,200,120,.22);
    border-radius: 14px; padding: 22px; }
  .div h3 { margin: 0 0 8px; color: #eaf7ee; font-size: 1.05rem; }
  .div p { margin: 0; color: #8fb89b; font-size: .85rem; line-height: 1.5; }
  .foot { text-align: center; color: #5f7d68; font-size: .75rem; padding: 24px;
    letter-spacing: 1px; }
`;

function landing(dest) {
  return `<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>OSCORP Industries</title><style>${LANDING_STYLE}</style></head>
<body>
  <header class="top">
    <span class="brand">OSCORP</span>
    <a class="btn" href="/${dest}">${dest === "dashboard" ? "Dashboard" : "Sign In"}</a>
  </header>
  <section class="hero">
    <h1>Advancing the human condition<br>through <span class="accent">responsible science</span>.</h1>
    <p>Oscorp Industries leads the world in biotechnology, aerospace and defense
    innovation. Our people push the boundaries of what is possible.</p>
  </section>
  <section class="divs">
    <div class="div"><h3>Biotech &amp; Genetics</h3>
      <p>Breakthrough gene therapies and performance research from our New York
      laboratories.</p></div>
    <div class="div"><h3>Aerospace Systems</h3>
      <p>Advanced flight platforms, propulsion and stability engineering.</p></div>
    <div class="div"><h3>Defense Technologies</h3>
      <p>Classified prototype programs in partnership with government agencies.</p></div>
  </section>
  <div class="foot">OSCORP &copy; 2026 &mdash; New York, NY</div>
</body></html>`;
}

// ---------------------------------------------------------------------------
// Routes
// ---------------------------------------------------------------------------
app.get("/", (req, res) => {
  res.send(landing(currentUser(req) ? "dashboard" : "login"));
});

app.get("/register", (req, res) => {
  if (currentUser(req)) return res.redirect("/dashboard");
  res.send(page("OSCORP - Register", `
<form method="post" action="/register">
  <label>Full Name</label>
  <input name="name" placeholder="Gwen Stacy" autofocus>
  <label>Employee ID (username)</label>
  <input name="username" placeholder="firstname.lastname">
  <label>Password</label>
  <input type="password" name="password" placeholder="********">
  <button type="submit">Create Account</button>
</form>
<p style="margin-top:16px;font-size:.85rem;">Already registered? <a href="/login">Sign in</a></p>`));
});

app.post("/register", (req, res) => {
  const name = String(req.body.name || "").trim();
  const username = String(req.body.username || "").trim();
  const password = String(req.body.password || "");
  if (!name || !username || !password) {
    return res.status(400).send(page("OSCORP - Register", `
<form method="post" action="/register">
  <label>Full Name</label><input name="name" value="${esc(name)}">
  <label>Employee ID (username)</label><input name="username" value="${esc(username)}">
  <label>Password</label><input type="password" name="password">
  <button type="submit">Create Account</button>
</form>
<div class="error">All fields are required.</div>`));
  }
  const exists = db.prepare("SELECT id FROM users WHERE username = ?").get(username);
  if (exists) {
    return res.status(409).send(page("OSCORP - Register", `
<form method="post" action="/register">
  <label>Full Name</label><input name="name" value="${esc(name)}">
  <label>Employee ID (username)</label><input name="username" value="${esc(username)}">
  <label>Password</label><input type="password" name="password">
  <button type="submit">Create Account</button>
</form>
<div class="error">That employee ID is already taken.</div>`));
  }
  const salt = crypto.randomBytes(16).toString("hex");
  const hash = hashPassword(password, salt);
  db.prepare(
    "INSERT INTO users (username, name, password_hash, salt, role) VALUES (?,?,?,?, 'intern')"
  ).run(username, name, hash, salt);

  const token = jwt.sign(
    { sub: username, name, role: "intern" },
    SECRET,
    { algorithm: "HS256", expiresIn: "1h" }
  );
  res.cookie("token", token, { httpOnly: true, sameSite: "lax" });
  res.redirect("/dashboard");
});

app.get("/login", (req, res) => {
  if (currentUser(req)) return res.redirect("/dashboard");
  res.send(page("OSCORP - Sign In", `
<form method="post" action="/login">
  <label>Employee ID</label>
  <input name="username" placeholder="firstname.lastname" autofocus>
  <label>Password</label>
  <input type="password" name="password" placeholder="********">
  <button type="submit">Sign In</button>
</form>
<p style="margin-top:16px;font-size:.85rem;">No account? <a href="/register">Register</a></p>`));
});

app.post("/login", (req, res) => {
  const username = String(req.body.username || "").trim();
  const password = String(req.body.password || "");
  const user = db.prepare("SELECT * FROM users WHERE username = ?").get(username);
  if (!user || hashPassword(password, user.salt) !== user.password_hash) {
    return res.status(401).send(page("OSCORP - Sign In", `
<form method="post" action="/login">
  <label>Employee ID</label><input name="username" value="${esc(username)}">
  <label>Password</label><input type="password" name="password">
  <button type="submit">Sign In</button>
</form>
<div class="error">Invalid credentials.</div>`));
  }
  const token = jwt.sign(
    { sub: user.username, name: user.name, role: user.role },
    SECRET,
    { algorithm: "HS256", expiresIn: "1h" }
  );
  res.cookie("token", token, { httpOnly: true, sameSite: "lax" });
  res.redirect("/dashboard");
});

app.get("/logout", (req, res) => {
  res.clearCookie("token");
  res.redirect("/login");
});

app.get("/dashboard", (req, res) => {
  const u = currentUser(req);
  if (!u) return res.redirect("/login");

  const own = db
    .prepare("SELECT * FROM projects WHERE owner = ? AND status = 'waiting' ORDER BY id DESC")
    .all(u.sub);
  const approved = db
    .prepare("SELECT * FROM projects WHERE status = 'approved' ORDER BY id DESC")
    .all();

  const ownHtml = own.length
    ? own.map((p) => `
      <div class="proj">
        <span class="pn">${esc(p.name)}</span>
        <span class="badge waiting">waiting</span>
        <div class="pm">#${p.id} &middot; ${esc(p.description).slice(0, 60)}${p.description.length > 60 ? "&hellip;" : ""}</div>
        <a href="/projects/${p.id}">view</a> &middot;
        <a href="/projects/${p.id}/edit">edit</a> &middot;
        <form method="post" action="/projects/${p.id}/delete" style="display:inline">
          <button class="small danger" type="submit">delete</button>
        </form>
      </div>`).join("")
    : `<p style="color:#8fb89b;font-size:.85rem;">No projects yet.</p>`;

  const approvedHtml = approved.length
    ? approved.map((p) => `
      <div class="proj">
        <span class="pn">${esc(p.name)}</span>
        <span class="badge approved">approved</span>
        <div class="pm">#${p.id} &middot; by ${esc(p.owner)}</div>
        <a href="/projects/${p.id}">view</a>
      </div>`).join("")
    : `<p style="color:#8fb89b;font-size:.85rem;">No approved projects.</p>`;

  res.send(page("OSCORP - Dashboard", `
<div class="nav"><a href="/logout">Sign out</a></div>
<div class="row"><span class="k">Name</span><span class="v">${esc(u.name)}</span></div>
<div class="row"><span class="k">Employee ID</span><span class="v">${esc(u.sub)}</span></div>
<div class="row"><span class="k">Role</span><span class="v">${esc(u.role)}</span></div>
<div class="row"><span class="k">Clearance</span><span class="v">Level 1</span></div>

<h2>Submit a Research Project</h2>
<form method="post" action="/projects">
  <label>Project Name</label>
  <input name="name" placeholder="Serum Stability Study">
  <label>Description</label>
  <textarea name="description" placeholder="Describe your research&hellip;"></textarea>
  <button type="submit">Submit for review</button>
</form>

<h2>Your Projects &mdash; Waiting for Approval</h2>
${ownHtml}

<h2>Approved Projects</h2>
${approvedHtml}`));
});

app.post("/projects", (req, res) => {
  const u = currentUser(req);
  if (!u) return res.redirect("/login");
  const name = String(req.body.name || "").trim();
  const description = String(req.body.description || "");
  if (!name) return res.redirect("/dashboard");
  db.prepare(
    "INSERT INTO projects (owner, name, description, status) VALUES (?,?,?, 'waiting')"
  ).run(u.sub, name, description);
  res.redirect("/dashboard");
});

app.get("/projects/:id", (req, res) => {
  const u = currentUser(req);
  if (!u) return res.redirect("/login");
  const p = db.prepare("SELECT * FROM projects WHERE id = ?").get(req.params.id);
  if (!p) {
    return res.status(404).send(page("OSCORP - Not Found", `
<p style="color:#f0a6a6;">404 &mdash; project not found.</p>
<a href="/dashboard">&larr; Back to dashboard</a>`));
  }
  if (p.status === "approved" && u.role !== "admin") {
    return res.status(403).send(page("OSCORP - Access Denied", `
<p style="color:#f0a6a6;font-size:1.05rem;">403 &mdash; Access Denied</p>
<div class="error">
  This project is <b>approved / classified</b>. Only <b>admin</b> personnel may
  open it.<br>Your current role: <code>${esc(u.role)}</code>.
</div>
<a href="/dashboard" style="display:inline-block;margin-top:16px;font-size:.85rem;">&larr; Back to dashboard</a>`));
  }
  if (p.owner !== u.sub && u.role !== "admin") {
    return res.status(403).send(page("OSCORP - Access Denied", `
<p style="color:#f0a6a6;font-size:1.05rem;">403 &mdash; Access Denied</p>
<div class="error">This project belongs to another researcher.</div>
<a href="/dashboard" style="display:inline-block;margin-top:16px;font-size:.85rem;">&larr; Back to dashboard</a>`));
  }

  const badge = p.status === "approved"
    ? `<span class="badge approved">approved</span>`
    : `<span class="badge waiting">waiting</span>`;
  res.send(page("OSCORP - " + esc(p.name), `
<div class="nav"><a href="/dashboard">&larr; Back to dashboard</a></div>
<h2 style="margin-top:6px;">${esc(p.name)} ${badge}</h2>
<div class="row"><span class="k">Owner</span><span class="v">${esc(p.owner)}</span></div>
<div class="row"><span class="k">Project ID</span><span class="v">#${p.id}</span></div>
<div class="desc">${esc(p.description)}</div>
${p.owner === u.sub || u.role === "admin"
  ? `<a href="/projects/${p.id}/edit" style="display:inline-block;margin-top:16px;font-size:.85rem;">Edit</a>`
  : ""}`));
});

app.get("/projects/:id/edit", (req, res) => {
  const u = currentUser(req);
  if (!u) return res.redirect("/login");
  const p = db.prepare("SELECT * FROM projects WHERE id = ?").get(req.params.id);
  if (!p) return res.status(404).send("not found");
  if (p.owner !== u.sub && u.role !== "admin") return res.status(403).send("forbidden");
  res.send(page("OSCORP - Edit Project", `
<h2>Edit Project</h2>
<form method="post" action="/projects/${p.id}/update">
  <label>Project Name</label>
  <input name="name" value="${esc(p.name)}">
  <label>Description</label>
  <textarea name="description">${esc(p.description)}</textarea>
  <button type="submit">Save changes</button>
</form>
<a href="/dashboard" style="display:inline-block;margin-top:16px;font-size:.85rem;">&larr; Back</a>`));
});

app.post("/projects/:id/update", (req, res) => {
  const u = currentUser(req);
  if (!u) return res.redirect("/login");
  const p = db.prepare("SELECT * FROM projects WHERE id = ?").get(req.params.id);
  if (!p) return res.status(404).send("not found");
  if (p.owner !== u.sub && u.role !== "admin") return res.status(403).send("forbidden");
  const name = String(req.body.name || "").trim();
  const description = String(req.body.description || "");
  if (name) {
    db.prepare("UPDATE projects SET name = ?, description = ? WHERE id = ?")
      .run(name, description, p.id);
  }
  res.redirect("/projects/" + p.id);
});

app.post("/projects/:id/delete", (req, res) => {
  const u = currentUser(req);
  if (!u) return res.redirect("/login");
  const p = db.prepare("SELECT * FROM projects WHERE id = ?").get(req.params.id);
  if (!p) return res.status(404).send("not found");
  if (p.owner !== u.sub && u.role !== "admin") return res.status(403).send("forbidden");
  db.prepare("DELETE FROM projects WHERE id = ?").run(p.id);
  res.redirect("/dashboard");
});

app.get("/robots.txt", (req, res) => {
  res.type("text/plain").send("User-agent: *\nDisallow: /projects\n");
});

app.get("/healthz", (req, res) => {
  res.send("ok");
});

const PORT = process.env.PORT || 8080;
app.listen(PORT, () => console.log(`OSCORP intranet listening on :${PORT}`));
