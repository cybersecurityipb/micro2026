// src/seed.js
//
// Run automatically by `npm start` (and safe to re-run manually via
// `node src/seed.js`) to (re)generate data/employees.json. This is an
// organizer-only utility — it is never exposed over HTTP.

const fs = require('fs');
const path = require('path');
const bcrypt = require('bcryptjs');
const config = require('./config');

const ROUNDS = 10;

// Plaintext passwords live only here, at seed time. The HTTP-facing JSON
// store only ever contains bcrypt hashes.
const seedUsers = [
  {
    employee_id: 'EMP001',
    username: 'm.webb',
    password: 'Executiv3Vault!22',
    name: 'Marcus Webb',
    email: 'm.webb@northbridge-holdings.com',
    department: 'executive',
    role: 'ceo',
    position: 'Chief Executive Officer',
    phone: '+1 (212) 555-0101',
    bio: 'Leading Northbridge Holdings since 2014. Focused on long-term portfolio growth.',
    flag: config.FLAG,
  },
  {
    employee_id: 'EMP002',
    username: 'd.cross',
    password: 'C00peration#99',
    name: 'Diana Cross',
    email: 'd.cross@northbridge-holdings.com',
    department: 'executive',
    role: 'coo',
    position: 'Chief Operating Officer',
    phone: '+1 (212) 555-0102',
    bio: 'Oversees day-to-day operations across all business units.',
  },
  {
    employee_id: 'EMP010',
    username: 'r.ortiz',
    password: 'R00tAccess#IT',
    name: 'Rafael Ortiz',
    email: 'r.ortiz@northbridge-holdings.com',
    department: 'it',
    role: 'admin',
    position: 'IT Systems Administrator',
    phone: '+1 (212) 555-0110',
    bio: 'Keeps the lights on. Owns the internal API gateway and SSO.',
  },
  {
    employee_id: 'EMP015',
    username: 's.patel',
    password: 'HrSecure#2025',
    name: 'Sana Patel',
    email: 's.patel@northbridge-holdings.com',
    department: 'hr',
    role: 'manager',
    position: 'HR Manager',
    phone: '+1 (212) 555-0115',
    bio: 'Handles onboarding, benefits, and internal policy.',
  },
  {
    employee_id: 'EMP022',
    username: 'j.kim',
    password: 'DevOps$Kim01',
    name: 'Jihun Kim',
    email: 'j.kim@northbridge-holdings.com',
    department: 'engineering',
    role: 'lead',
    position: 'Engineering Team Lead',
    phone: '+1 (212) 555-0122',
    bio: 'Leads the platform team. Shipped the API v2 migration.',
  },
  {
    employee_id: 'EMP031',
    username: 'l.nguyen',
    password: 'F1nanceLN!',
    name: 'Linh Nguyen',
    email: 'l.nguyen@northbridge-holdings.com',
    department: 'finance',
    role: 'analyst',
    position: 'Financial Analyst',
    phone: '+1 (212) 555-0131',
    bio: 'Quarterly reporting and budget forecasting.',
  },
  {
    employee_id: 'EMP040',
    username: 't.brown',
    password: 'Marketing@Brown',
    name: 'Tessa Brown',
    email: 't.brown@northbridge-holdings.com',
    department: 'marketing',
    role: 'employee',
    position: 'Marketing Specialist',
    phone: '+1 (212) 555-0140',
    bio: 'Runs the company newsletter and brand campaigns.',
  },
  {
    employee_id: 'EMP045',
    username: 'intern_alex',
    password: 'Welcome2026!',
    name: 'Alex Santoso',
    email: 'intern_alex@northbridge-holdings.com',
    department: 'operations',
    role: 'intern',
    position: 'Operations Intern',
    phone: '+1 (212) 555-0145',
    bio: 'New here! Still learning where everything is.',
  },
  {
    employee_id: 'EMP050',
    username: 'k.oconnor',
    password: 'Sal3sForce#1',
    name: "Kevin O'Connor",
    email: 'k.oconnor@northbridge-holdings.com',
    department: 'sales',
    role: 'employee',
    position: 'Account Executive',
    phone: '+1 (212) 555-0150',
    bio: 'East coast accounts. On the road most weeks.',
  },
];

function seed() {
  const hashed = seedUsers.map((u) => {
    const { password, ...rest } = u;
    return {
      ...rest,
      password_hash: bcrypt.hashSync(password, ROUNDS),
    };
  });

  const outPath = path.join(__dirname, '..', 'data', 'employees.json');
  fs.writeFileSync(outPath, JSON.stringify(hashed, null, 2));
  console.log(`Seeded ${hashed.length} employees -> ${outPath}`);
}

seed();
