// src/db.js
//
// Minimal in-memory "database". Loaded once from data/employees.json at
// startup. Mutations (e.g. profile updates) only affect the running
// process's memory — resets on restart, which is the expected behaviour
// for a competition instance.

const fs = require('fs');
const path = require('path');

const DATA_PATH = path.join(__dirname, '..', 'data', 'employees.json');

let employees = JSON.parse(fs.readFileSync(DATA_PATH, 'utf-8'));

function getAll() {
  return employees;
}

function findByUsername(username) {
  return employees.find((u) => u.username === username);
}

function findById(employeeId) {
  return employees.find((u) => u.employee_id === employeeId);
}

function updateById(employeeId, patch) {
  const user = findById(employeeId);
  if (!user) return null;
  Object.keys(patch).forEach((key) => {
    if (Object.hasOwn(user, key)) user[key] = patch[key];
  });
  return user;
}

// Fields that should never appear in any public-facing API response.
const PRIVATE_FIELDS = ['password_hash'];

function redact(user) {
  if (!user) return user;
  const clone = { ...user };
  PRIVATE_FIELDS.forEach((f) => delete clone[f]);
  return clone;
}

// employees/search results are intentionally thin — directory-style info
// only, nothing internal.
const DIRECTORY_FIELDS = ['employee_id', 'name', 'department', 'position', 'email'];

function toDirectoryEntry(user) {
  const entry = {};
  DIRECTORY_FIELDS.forEach((f) => {
    entry[f] = user[f];
  });
  return entry;
}

module.exports = {
  getAll,
  findByUsername,
  findById,
  updateById,
  redact,
  toDirectoryEntry,
};
