// Zero-config defaults so the challenge runs with just `npm start`.
// GZCTF injects the per-team dynamic flag as GZCTF_FLAG when the
// container starts (Dynamic Container mode). FLAG is kept as a manual
// override for non-GZCTF deployments; the literal string below is only
// ever used for local `docker compose up` testing.
module.exports = {
  JWT_SECRET: process.env.JWT_SECRET || 'Acc0unting_2026_Transaction_Signer_9PkL2xQ7mZ',
  FLAG: process.env.GZCTF_FLAG || process.env.FLAG || 'ITFEST2026{S4ld0_M1nus_M41ah_UnTUng_D3vEl0p3r_N4ng15}',
  PORT: process.env.PORT || 3000,
};
