const { DatabaseSync } = require('node:sqlite');
const bcrypt = require('bcryptjs');

const db = new DatabaseSync(process.env.DB_PATH || ':memory:');

db.exec(`
  CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    full_name TEXT,
    email TEXT,
    phone TEXT,
    balance INTEGER NOT NULL DEFAULT 0,
    role TEXT NOT NULL DEFAULT 'user',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
  );

  CREATE TABLE IF NOT EXISTS invoices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    type TEXT NOT NULL,               -- 'transfer' | 'purchase'
    amount INTEGER NOT NULL,
    recipient TEXT,
    status TEXT NOT NULL DEFAULT 'pending', -- 'pending' | 'completed'
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
  );

  CREATE TABLE IF NOT EXISTS vouchers (
    code TEXT PRIMARY KEY,
    value INTEGER NOT NULL,
    used INTEGER NOT NULL DEFAULT 0,
    used_by INTEGER
  );

  CREATE TABLE IF NOT EXISTS purchases (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    item_id INTEGER NOT NULL,
    amount INTEGER NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
  );
`);

// --- Prepared statements (parameterized, no string concatenation anywhere) ---
const stmts = {
  insertUser: db.prepare(
    'INSERT INTO users (username, password_hash, full_name, email, phone, balance, role) VALUES (?, ?, ?, ?, ?, ?, ?)'
  ),
  getUserByUsername: db.prepare('SELECT * FROM users WHERE username = ?'),
  getUserById: db.prepare('SELECT * FROM users WHERE id = ?'),
  setBalance: db.prepare('UPDATE users SET balance = ? WHERE id = ?'),
  incrementBalance: db.prepare('UPDATE users SET balance = balance + ? WHERE id = ?'),
  decrementBalance: db.prepare('UPDATE users SET balance = balance - ? WHERE id = ?'),

  insertInvoice: db.prepare(
    'INSERT INTO invoices (user_id, type, amount, recipient, status) VALUES (?, ?, ?, ?, ?)'
  ),
  getInvoiceByIdForUser: db.prepare('SELECT * FROM invoices WHERE id = ? AND user_id = ?'),
  getInvoicesForUser: db.prepare('SELECT * FROM invoices WHERE user_id = ? ORDER BY id DESC'),

  getVoucher: db.prepare('SELECT * FROM vouchers WHERE code = ?'),
  insertVoucher: db.prepare('INSERT INTO vouchers (code, value, used) VALUES (?, ?, 0)'),
  markVoucherUsed: db.prepare('UPDATE vouchers SET used = 1, used_by = ? WHERE code = ?'),

  insertPurchase: db.prepare('INSERT INTO purchases (user_id, item_id, amount) VALUES (?, ?, ?)'),
  getPurchasesForUser: db.prepare('SELECT * FROM purchases WHERE user_id = ? ORDER BY id DESC'),
};

function seed() {
  const existing = stmts.getUserByUsername.get('player');
  if (existing) return;

  const playerHash = bcrypt.hashSync('player123', 10);
  const merchantHash = bcrypt.hashSync(require('crypto').randomBytes(16).toString('hex'), 10);

  stmts.insertUser.run('player', playerHash, 'Player One', 'player@example.com', '+62800000001', 100, 'user');
  stmts.insertUser.run('merchant', merchantHash, 'Merchant Services Inc.', 'billing@merchant.example', '+62800000002', 0, 'merchant');

  // Tutorial voucher - properly single-use, genuine dead end for auto scanners
  stmts.insertVoucher.run('WELCOME10', 10);
}

seed();

module.exports = { db, stmts };
