// src/utils/jwt.js

const jwt = require('jsonwebtoken');
const config = require('../config');

/**
 * Mints a fresh session token for a user, based on whatever their
 * department/role currently is in the database at the moment of login.
 *
 * Important: this snapshot is only taken at login time. If a user's
 * department changes after a token has already been issued, that token
 * keeps reflecting the OLD department until the user logs in again and
 * a new token is minted.
 */
function signEmployeeToken(user) {
  const payload = {
    employee_id: user.employee_id,
    username: user.username,
    department: user.department,
    role: user.role,
  };

  return jwt.sign(payload, config.JWT_SECRET, {
    algorithm: config.JWT_ALG,
    issuer: config.JWT_ISSUER,
    expiresIn: config.JWT_EXPIRES_IN,
  });
}

function verifyEmployeeToken(token) {
  return jwt.verify(token, config.JWT_SECRET, {
    algorithms: [config.JWT_ALG],
    issuer: config.JWT_ISSUER,
  });
}

module.exports = { signEmployeeToken, verifyEmployeeToken };
