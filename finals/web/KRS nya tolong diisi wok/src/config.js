'use strict';

const fs = require('fs');
const path = require('path');

function getFlag() {
  const flagFile = process.env.FLAG_FILE;

  if (flagFile) {
    try {
      const content = fs.readFileSync(flagFile, 'utf8').trim();
      if (content) return content;
    } catch (err) {
    }
  }

  return (
    process.env.GZCTF_FLAG ||
    process.env.FLAG ||
    'ITFest26{TEST_FLAG_FOR_LOCAL}'
  );
}

module.exports = {
  getFlag,

  PORT: parseInt(process.env.PORT, 10) || 3000,

  JWT_SECRET:
    process.env.JWT_SECRET ||
    'siakad-jomokerto-dev-secret-do-not-use-in-real-life',

  DB_PATH:
    process.env.DB_PATH ||
    path.join(__dirname, '..', 'data', 'siakad.db'),
};