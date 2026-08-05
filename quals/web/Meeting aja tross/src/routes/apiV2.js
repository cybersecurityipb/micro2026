// src/routes/apiV2.js

const express = require('express');
const db = require('../db');
const config = require('../config');
const { requireAuth, requireExecutiveDepartment } = require('../middleware/auth');

const router = express.Router();

const ANNOUNCEMENTS = [
  {
    id: 1,
    title: 'Welcome to the new Employee Portal',
    body:
      "We've rebuilt the internal portal from the ground up. Profile, " +
      'directory search, and announcements have all moved to the new API. ' +
      'Please report any issues to the IT desk.',
    date: '2026-04-02',
    author: 'IT Department',
  },
  {
    id: 2,
    title: 'Reminder: API v1 sunset',
    body:
      'A friendly reminder that the legacy /api/v1 namespace was deprecated ' +
      'as part of the portal rebuild. All internal tools and scripts should ' +
      'be migrated to /api/v2. Removal is tracked under JIRA-1182; please do ' +
      'not build any new integrations against v1.',
    date: '2026-04-09',
    author: 'IT Department',
  },
  {
    id: 3,
    title: 'Q2 All-Hands — Save the Date',
    body:
      'Quarterly all-hands will be held on the last Friday of the quarter. ' +
      'Calendar invites to follow from the EA team.',
    date: '2026-05-01',
    author: 'Executive Office',
  },
  {
    id: 4,
    title: 'Office Wifi Maintenance',
    body:
      '3rd floor wifi access points will be replaced this weekend. Expect ' +
      'brief outages Saturday morning.',
    date: '2026-05-12',
    author: 'IT Department',
  },
];

// --- Profile -----------------------------------------------------------

router.get('/profile', requireAuth, (req, res) => {
  const user = db.findById(req.user.employee_id);
  if (!user) return res.status(404).json({ error: 'Employee record not found.' });
  return res.json(db.redact(user));
});

// The CURRENT, intentionally-narrow update endpoint. Only contact-info
// style fields can be touched here — this is the one actually linked from
// the Profile page in the UI.
const V2_EDITABLE_FIELDS = ['phone', 'bio'];

router.put('/profile/update', requireAuth, (req, res) => {
  const user = db.findById(req.user.employee_id);
  if (!user) return res.status(404).json({ error: 'Employee record not found.' });

  const patch = {};
  Object.keys(req.body || {}).forEach((key) => {
    if (V2_EDITABLE_FIELDS.includes(key)) {
      patch[key] = req.body[key];
    }
  });

  db.updateById(user.employee_id, patch);
  return res.json({ success: true, profile: db.redact(user) });
});

// --- Announcements -------------------------------------------------------

router.get('/announcements', requireAuth, (req, res) => {
  return res.json(ANNOUNCEMENTS);
});

// --- Employee directory search -------------------------------------------

router.get('/employees/search', requireAuth, (req, res) => {
  const q = (req.query.q || '').toLowerCase().trim();
  const results = db
    .getAll()
    .filter((u) => {
      if (!q) return true;
      return (
        u.name.toLowerCase().includes(q) ||
        u.department.toLowerCase().includes(q) ||
        u.position.toLowerCase().includes(q)
      );
    })
    .map(db.toDirectoryEntry);

  return res.json({ count: results.length, results });
});

// --- Debug / build info ---------------------------------------------------
// Public, unauthenticated. Standard build-info endpoint left over from CI.

router.get('/debug', (req, res) => {
  return res.json({
    version: config.API_VERSION,
    jwt_alg: config.JWT_ALG,
    issuer: config.JWT_ISSUER,
  });
});

// --- Users export (undocumented, executive-only) ---------------------------
// Not linked anywhere in the current UI. Originally built as a one-off for
// the board reporting tool; still mounted because nobody got around to
// moving it behind the internal admin gateway.

router.get('/users/export', requireAuth, requireExecutiveDepartment, (req, res) => {
  const allUsers = db.getAll();
  return res.json({
    exported_at: new Date().toISOString(),
    exported_by: req.user.username,
    record_count: allUsers.length,
    // Full HR record per employee, including any confidential fields
    // (e.g. the CEO record carries the internal flag field) — but never
    // raw credential material.
    users: allUsers.map(db.redact),
  });
});

module.exports = router;
