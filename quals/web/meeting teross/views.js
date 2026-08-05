function escapeHtml(str) {
  if (typeof str !== 'string') return '';
  return str
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

function page(title, body) {
  return `<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>${escapeHtml(title)} — Coffer</title>
<link rel="stylesheet" href="/style.css" />
</head>
<body>
${body}
</body>
</html>`;
}

function renderLogin({ error } = {}) {
  const errorHtml = error
    ? `<div class="form-error">${escapeHtml(error)}</div>`
    : '';

  return page(
    'Sign in',
    `
  <section class="auth-screen">
    <div class="auth-card">
      <div class="auth-mark"><span class="auth-mark-glyph">§</span></div>
      <h1 class="auth-title">Coffer</h1>
      <p class="auth-subtitle">Sign in to your account</p>

      ${errorHtml}

      <form method="POST" action="/login">
        <label class="field-label" for="login-username">Username</label>
        <input class="field-input" id="login-username" name="username" placeholder="e.g. jane_doe" autocomplete="username" required />

        <label class="field-label" for="login-password">Password</label>
        <input class="field-input" id="login-password" name="password" type="password" placeholder="••••••••" autocomplete="current-password" required />

        <button class="btn btn-primary btn-block" type="submit">Sign in</button>
      </form>

      <p class="auth-demo-hint">Demo account — <code>player</code> / <code>player123</code></p>
      <div class="auth-divider"></div>
      <p class="auth-switch">New to Coffer? <a href="/register">Open an account</a></p>
    </div>
  </section>
`
  );
}

function renderRegister({ error, values = {} } = {}) {
  const errorHtml = error
    ? `<div class="form-error">${escapeHtml(error)}</div>`
    : '';

  return page(
    'Open an account',
    `
  <section class="auth-screen">
    <div class="auth-card auth-card-wide">
      <div class="auth-mark"><span class="auth-mark-glyph">§</span></div>
      <h1 class="auth-title">Open an account</h1>
      <p class="auth-subtitle">Takes about two minutes</p>

      ${errorHtml}

      <form method="POST" action="/register">
        <div class="field-section-label">Personal information</div>
        <label class="field-label" for="reg-fullname">Full name</label>
        <input class="field-input" id="reg-fullname" name="fullName" placeholder="Jane Doe" autocomplete="name" value="${escapeHtml(values.fullName || '')}" required />

        <div class="field-row">
          <div>
            <label class="field-label" for="reg-email">Email address</label>
            <input class="field-input" id="reg-email" name="email" type="email" placeholder="jane@company.com" autocomplete="email" value="${escapeHtml(values.email || '')}" required />
          </div>
          <div>
            <label class="field-label" for="reg-phone">Phone number</label>
            <input class="field-input" id="reg-phone" name="phone" type="tel" placeholder="+62 812-3456-7890" autocomplete="tel" value="${escapeHtml(values.phone || '')}" required />
          </div>
        </div>

        <div class="field-section-label">Account details</div>
        <label class="field-label" for="reg-username">Username</label>
        <input class="field-input" id="reg-username" name="username" placeholder="jane_doe" autocomplete="username" value="${escapeHtml(values.username || '')}" required />

        <div class="field-row">
          <div>
            <label class="field-label" for="reg-password">Password</label>
            <input class="field-input" id="reg-password" name="password" type="password" placeholder="At least 6 characters" autocomplete="new-password" required />
          </div>
          <div>
            <label class="field-label" for="reg-confirm">Confirm password</label>
            <input class="field-input" id="reg-confirm" name="confirmPassword" type="password" placeholder="Re-enter password" autocomplete="new-password" required />
          </div>
        </div>

        <label class="checkbox-row">
          <input type="checkbox" name="agreeTerms" value="on" />
          <span>I agree to the <a href="#">Terms of Service</a> and <a href="#">Privacy Policy</a></span>
        </label>

        <button class="btn btn-primary btn-block" type="submit">Create account</button>
      </form>

      <div class="auth-divider"></div>
      <p class="auth-switch">Already have an account? <a href="/login">Sign in</a></p>
    </div>
  </section>
`
  );
}

module.exports = { renderLogin, renderRegister, escapeHtml };
