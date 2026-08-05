const express = require('express');
const path = require('path');
const cookieParser = require('cookie-parser');
const helmet = require('helmet');
const bcrypt = require('bcryptjs');
const jwt = require('jsonwebtoken');
const { stmts } = require('./db');
const config = require('./config');
const { renderLogin, renderRegister } = require('./views');

const app = express();
const PORT = config.PORT;
const JWT_SECRET = config.JWT_SECRET;
const FLAG = config.FLAG;

// --- Security hardening (all genuinely correct - not the vulnerability) ---
app.use(
  helmet({
    contentSecurityPolicy: {
      directives: {
        defaultSrc: ["'self'"],
        scriptSrc: ["'self'"],
        styleSrc: ["'self'", "'unsafe-inline'"],
        imgSrc: ["'self'", 'data:'],
        objectSrc: ["'none'"],
        frameAncestors: ["'none'"],
        upgradeInsecureRequests: null,
      },
    },
  })
);
app.use(express.json());
app.use(express.urlencoded({ extended: false }));
app.use(cookieParser());
app.use(express.static(path.join(__dirname, 'public')));

const SHOP_ITEMS = [
  { id: 1, name: 'Premium Monthly Report', price: 500, flag: false },
  { id: 2, name: 'Priority Support Badge', price: 2500, flag: false },
  { id: 3, name: 'CEO Secret Archive', price: 50000, flag: true },
];

// --- Auth helpers ---
function signToken(user) {
  return jwt.sign({ uid: user.id, username: user.username, role: user.role }, JWT_SECRET, {
    expiresIn: '2h',
    algorithm: 'HS256',
  });
}

function requireAuth(req, res, next) {
  const token = req.cookies.token;
  if (!token) return res.status(401).json({ error: 'Not authenticated' });
  try {
    const payload = jwt.verify(token, JWT_SECRET, { algorithms: ['HS256'] });
    const user = stmts.getUserById.get(payload.uid);
    if (!user) return res.status(401).json({ error: 'Not authenticated' });
    req.user = user;
    next();
  } catch (e) {
    return res.status(401).json({ error: 'Not authenticated' });
  }
}

function isValidUsername(u) {
  return typeof u === 'string' && /^[a-zA-Z0-9_]{3,20}$/.test(u);
}

function isPositiveInt(n) {
  return Number.isInteger(n) && n > 0;
}

// =====================================================================
// AUTH
// =====================================================================
function isValidEmail(e) {
  return typeof e === 'string' && /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(e) && e.length <= 100;
}

function isValidPhone(p) {
  return typeof p === 'string' && /^\+?[0-9\s-]{8,20}$/.test(p);
}

function isValidFullName(n) {
  return typeof n === 'string' && n.trim().length >= 2 && n.trim().length <= 80;
}

// Shared core logic - used by both the JSON API (exploit-facing) and the
// HTML form routes (browser-facing). Validation and DB writes happen in one
// place; only the response format (JSON vs redirect) differs by caller.
function performRegister({ fullName, email, phone, username, password, confirmPassword, agreeTerms }) {
  if (!isValidFullName(fullName)) return { error: 'Please enter your full name' };
  if (!isValidEmail(email)) return { error: 'Please enter a valid email address' };
  if (!isValidPhone(phone)) return { error: 'Please enter a valid phone number' };
  if (!isValidUsername(username)) return { error: 'Username must be 3-20 characters (letters, numbers, underscore)' };
  if (typeof password !== 'string' || password.length < 6) return { error: 'Password must be at least 6 characters' };
  if (password !== confirmPassword) return { error: 'Passwords do not match' };
  if (!agreeTerms) return { error: 'You must agree to the Terms of Service' };

  const existing = stmts.getUserByUsername.get(username); // parameterized, no injection
  if (existing) return { error: 'Username already taken' };

  const hash = bcrypt.hashSync(password, 10);
  const info = stmts.insertUser.run(username, hash, fullName.trim(), email, phone, 100, 'user'); // starting balance: 100
  const user = stmts.getUserById.get(info.lastInsertRowid);
  return { user };
}

function performLogin({ username, password }) {
  if (!isValidUsername(username) || typeof password !== 'string') {
    return { error: 'Invalid credentials' };
  }
  const user = stmts.getUserByUsername.get(username); // parameterized
  if (!user || !bcrypt.compareSync(password, user.password_hash)) {
    return { error: 'Invalid credentials' };
  }
  return { user };
}

function setAuthCookie(res, user) {
  const token = signToken(user);
  res.cookie('token', token, {
    httpOnly: true,
    secure: true,
    sameSite: 'strict',
    maxAge: 2 * 60 * 60 * 1000,
  });
}

app.post('/api/auth/register', (req, res) => {
  const { user, error } = performRegister(req.body || {});
  if (error) return res.status(400).json({ error });
  setAuthCookie(res, user);
  res.json({ success: true, username: user.username, fullName: user.full_name, balance: user.balance });
});

app.post('/api/auth/login', (req, res) => {
  const { user, error } = performLogin(req.body || {});
  if (error) return res.status(401).json({ error });
  setAuthCookie(res, user);
  res.json({ success: true, username: user.username, fullName: user.full_name, balance: user.balance });
});

app.post('/api/auth/logout', (req, res) => {
  res.clearCookie('token');
  res.json({ success: true });
});

app.get('/api/auth/me', requireAuth, (req, res) => {
  res.json({ username: req.user.username, fullName: req.user.full_name, role: req.user.role, balance: req.user.balance });
});

// =====================================================================
// AUTH — browser-facing HTML pages (real <form> POSTs, zero client JS
// dependency: this works even if JavaScript fails to load or execute)
// =====================================================================
app.get('/', (req, res) => res.redirect('/login'));

app.get('/login', (req, res) => {
  res.send(renderLogin({ error: req.query.error }));
});

app.post('/login', (req, res) => {
  const { user, error } = performLogin(req.body || {});
  if (error) return res.send(renderLogin({ error }));
  setAuthCookie(res, user);
  res.redirect('/dashboard.html');
});

app.get('/register', (req, res) => {
  res.send(renderRegister({ error: req.query.error }));
});

app.post('/register', (req, res) => {
  const body = req.body || {};
  const { user, error } = performRegister({ ...body, agreeTerms: body.agreeTerms === 'on' });
  if (error) {
    return res.send(renderRegister({ error, values: body }));
  }
  setAuthCookie(res, user);
  res.redirect('/dashboard.html');
});

app.post('/logout', (req, res) => {
  res.clearCookie('token');
  res.redirect('/login');
});

// =====================================================================
// WALLET
// =====================================================================
app.get('/api/wallet/balance', requireAuth, (req, res) => {
  const fresh = stmts.getUserById.get(req.user.id);
  res.json({ balance: fresh.balance });
});

app.get('/api/wallet/history', requireAuth, (req, res) => {
  const invoices = stmts.getInvoicesForUser.all(req.user.id);
  const purchases = stmts.getPurchasesForUser.all(req.user.id);
  res.json({ invoices, purchases });
});

// Transfer: fully correct, atomic-order logic. This is NOT the vulnerability.
app.post('/api/wallet/transfer', requireAuth, (req, res) => {
  const { to, amount } = req.body || {};
  if (typeof to !== 'string' || !isPositiveInt(amount)) {
    return res.status(400).json({ error: 'Invalid transfer request' });
  }

  const recipient = stmts.getUserByUsername.get(to);
  if (!recipient) return res.status(404).json({ error: 'Recipient not found' });

  const sender = stmts.getUserById.get(req.user.id);
  if (sender.balance < amount) {
    return res.status(400).json({ error: 'Insufficient balance' });
  }

  // 1. check balance (done above)
  // 2. create invoice
  const info = stmts.insertInvoice.run(sender.id, 'transfer', amount, to, 'pending');
  // 3. deduct balance
  stmts.decrementBalance.run(amount, sender.id);
  // 4. "commit" (no separate settlement pipeline exists yet - see refund note)

  const updated = stmts.getUserById.get(sender.id);
  res.json({
    success: true,
    invoiceId: info.lastInsertRowid,
    message: `Transferred ${amount} to ${to}`,
    balance: updated.balance,
  });
});

// Refund: THE VULNERABILITY.
// Balance is credited BEFORE the invoice status is validated, and there is
// no "already refunded" flag set on the pending-rejection path. Since
// transfer invoices never transition out of 'pending' (no settlement job
// exists in this build), every refund call on a transfer invoice succeeds
// in crediting the account, and can be replayed indefinitely.
app.post('/api/wallet/refund', requireAuth, (req, res) => {
  const { invoiceId } = req.body || {};
  if (!isPositiveInt(invoiceId)) {
    return res.status(400).json({ error: 'Invalid invoice id' });
  }

  const invoice = stmts.getInvoiceByIdForUser.get(invoiceId, req.user.id);
  if (!invoice) return res.status(404).json({ error: 'Invoice not found' });
  if (invoice.type !== 'transfer') {
    return res.status(400).json({ error: 'Only transfer invoices are refundable' });
  }

  stmts.incrementBalance.run(invoice.amount, req.user.id);
  const updated = stmts.getUserById.get(req.user.id);

  if (invoice.status !== 'completed') {
    return res.status(200).json({
      success: false,
      message: 'Invoice is still pending settlement. Refund will finalize once settled.',
      balance: updated.balance,
    });
  }

  res.json({ success: true, message: 'Refund completed', balance: updated.balance });
});

// =====================================================================
// VOUCHER (decoy feature - correctly single-use, genuine dead end)
// =====================================================================
app.post('/api/voucher/redeem', requireAuth, (req, res) => {
  const { code } = req.body || {};
  if (typeof code !== 'string' || code.length > 40) {
    return res.status(400).json({ error: 'Invalid voucher code' });
  }
  const voucher = stmts.getVoucher.get(code); // parameterized
  if (!voucher) return res.status(404).json({ error: 'Voucher not found' });
  if (voucher.used) return res.status(400).json({ error: 'Voucher already used' });

  stmts.markVoucherUsed.run(req.user.id, code);
  stmts.incrementBalance.run(voucher.value, req.user.id);
  const updated = stmts.getUserById.get(req.user.id);
  res.json({ success: true, credited: voucher.value, balance: updated.balance });
});

// =====================================================================
// SHOP
// =====================================================================
app.get('/api/shop/items', requireAuth, (req, res) => {
  res.json({
    items: SHOP_ITEMS.map((i) => ({ id: i.id, name: i.name, price: i.price })),
  });
});

app.post('/api/shop/purchase', requireAuth, (req, res) => {
  const { itemId } = req.body || {};
  const item = SHOP_ITEMS.find((i) => i.id === itemId);
  if (!item) return res.status(404).json({ error: 'Item not found' });

  const user = stmts.getUserById.get(req.user.id);
  if (user.balance < item.price) {
    return res.status(400).json({ error: 'Insufficient balance' });
  }

  stmts.decrementBalance.run(item.price, user.id);
  stmts.insertPurchase.run(user.id, item.id, item.price);
  const updated = stmts.getUserById.get(user.id);

  const payload = { success: true, item: item.name, balance: updated.balance };
  if (item.flag) payload.flag = FLAG;
  res.json(payload);
});

app.use((req, res) => res.status(404).json({ error: 'Not found' }));

app.listen(PORT, () => {
  console.log(`The Accountant running on port ${PORT}`);
});
