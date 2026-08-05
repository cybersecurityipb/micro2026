module.exports = {
  PORT: process.env.PORT || 3000,

  // HS256 signing secret for employee session tokens.
  JWT_SECRET: process.env.JWT_SECRET || 'NB-Portal-2026-9f3a7c1e5d8b2f6a4c0e9d7b3f1a8c5e',

  JWT_ISSUER: 'internal',
  JWT_ALG: 'HS256',
  JWT_EXPIRES_IN: '2h',

  API_VERSION: '2.3',

  // GZCTF injects the per-team dynamic flag as GZCTF_FLAG when the
  // container starts (Dynamic Container mode). FLAG is kept as a manual
  // override for non-GZCTF deployments, and the literal string below is
  // only ever used for local `docker compose up` testing.
  FLAG: process.env.GZCTF_FLAG || process.env.FLAG || 'ITFest26{busin3ss_l0g1c_b34ts_jwt_4lg0_every_t1me}',

  COMPANY_NAME: 'Northbridge Holdings',
};
