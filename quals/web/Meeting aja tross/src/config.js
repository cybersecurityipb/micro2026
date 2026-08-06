const fs = require('fs');

function requireEnvironment(name) {
  const value = process.env[name];
  if (!value) {
    throw new Error(`${name} is required; start through docker-entrypoint.sh`);
  }
  return value;
}

function readDynamicFlag() {
  const value = fs.readFileSync(requireEnvironment('FLAG_FILE'), 'utf8');
  if (!value) throw new Error('dynamic flag file is empty');
  return value;
}

module.exports = {
  PORT: process.env.PORT || 3000,

  // HS256 signing secret for employee session tokens.
  JWT_SECRET: requireEnvironment('JWT_SECRET'),

  JWT_ISSUER: 'internal',
  JWT_ALG: 'HS256',
  JWT_EXPIRES_IN: '2h',

  API_VERSION: '2.3',

  FLAG: readDynamicFlag(),

  COMPANY_NAME: 'Northbridge Holdings',
};
