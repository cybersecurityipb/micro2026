// src/routes/auth.js

const express = require('express');
const bcrypt = require('bcryptjs');
const db = require('../db');
const { signEmployeeToken } = require('../utils/jwt');

const router = express.Router();

router.post('/login', (req, res) => {
  const { username, password } = req.body || {};

  if (!username || !password) {
    return res.status(400).json({ error: 'username and password are required.' });
  }

  const user = db.findByUsername(username);
  if (!user) {
    return res.status(401).json({ error: 'Invalid credentials.' });
  }

  const ok = bcrypt.compareSync(password, user.password_hash);
  if (!ok) {
    return res.status(401).json({ error: 'Invalid credentials.' });
  }

  // Token is minted from the user's CURRENT department/role in the DB.
  const token = signEmployeeToken(user);

  return res.json({
    token,
    profile: db.redact(user),
  });
});

module.exports = router;
