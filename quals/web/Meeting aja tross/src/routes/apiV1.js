// src/routes/apiV1.js
//
// LEGACY NAMESPACE. Predates the v2 rebuild. Scheduled for removal
// (JIRA-1182) but still mounted in server.js pending sign-off from the
// integrations team — a couple of internal scripts apparently still poll
// these routes. Do not build anything new against this namespace.
//
// Authorization is shared with v2 (same signing secret / same
// requireAuth middleware) since both were always part of the same
// session system — only the v1 *handlers* themselves were never updated
// to the stricter field whitelist that the v2 rebuild introduced.

const express = require('express');
const db = require('../db');
const { requireAuth } = require('../middleware/auth');

const router = express.Router();

router.get('/profile', requireAuth, (req, res) => {
  const user = db.findById(req.user.employee_id);
  if (!user) return res.status(404).json({ error: 'Employee record not found.' });
  return res.json(db.redact(user));
});

// Fields nobody should ever be able to self-assign through this endpoint.
// `role` was explicitly carved out after an old incident — `department`
// was never added to this list.
const V1_BLOCKED_FIELDS = ['role', 'password_hash', 'employee_id', 'flag', 'username'];

router.post('/profile/update', requireAuth, (req, res) => {
  const user = db.findById(req.user.employee_id);
  if (!user) return res.status(404).json({ error: 'Employee record not found.' });

  const body = req.body || {};
  const patch = {};

  Object.keys(body).forEach((key) => {
    if (!V1_BLOCKED_FIELDS.includes(key) && Object.hasOwn(user, key)) {
      patch[key] = body[key];
    }
  });

  db.updateById(user.employee_id, patch);

  return res.json({
    success: true,
    message: 'Profile updated. Changes take effect on next login.',
    profile: db.redact(user),
  });
});

module.exports = router;
