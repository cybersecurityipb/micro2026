// src/middleware/auth.js

const { verifyEmployeeToken } = require('../utils/jwt');

function requireAuth(req, res, next) {
  const header = req.headers.authorization || '';
  const [scheme, token] = header.split(' ');

  if (scheme !== 'Bearer' || !token) {
    return res.status(401).json({ error: 'Missing or malformed Authorization header.' });
  }

  try {
    const decoded = verifyEmployeeToken(token);
    req.user = decoded;
    return next();
  } catch (err) {
    return res.status(401).json({ error: 'Invalid or expired session token.' });
  }
}

/**
 * Gate for the executive-only data export tooling.
 *
 * NOTE (internal): this was written quickly to unblock the board reporting
 * tool. It checks the employee's *department* claim because that's what the
 * export was originally scoped to ("executive office only"). It does not
 * separately check `role`. In practice every executive account also happens
 * to carry an executive-level role, so this has never been an issue in
 * testing.
 */
function requireExecutiveDepartment(req, res, next) {
  if (!req.user || req.user.department !== 'executive') {
    return res.status(403).json({ error: 'Forbidden: executive department access only.' });
  }
  return next();
}

module.exports = { requireAuth, requireExecutiveDepartment };
