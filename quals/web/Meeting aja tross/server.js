// server.js

const express = require('express');
const path = require('path');
const config = require('./src/config');

const authRoutes = require('./src/routes/auth');
const apiV1Routes = require('./src/routes/apiV1');
const apiV2Routes = require('./src/routes/apiV2');

const app = express();

app.use(express.json());

// Static frontend (login page, dashboard, profile, search, announcements,
// and the API docs page). robots.txt also lives in here.
app.use(express.static(path.join(__dirname, 'public')));

// Auth is shared — both namespaces issue/accept the same signed tokens.
app.use('/api/v1/auth', authRoutes);
app.use('/api/v2/auth', authRoutes);

// Current API, used by the frontend.
app.use('/api/v2', apiV2Routes);

// Legacy API — still mounted, not documented, not linked from the UI.
app.use('/api/v1', apiV1Routes);

app.get('/healthz', (req, res) => res.json({ status: 'ok' }));

app.use((req, res) => {
  res.status(404).json({ error: 'Not found.' });
});

app.listen(config.PORT, () => {
  console.log(`${config.COMPANY_NAME} portal listening on port ${config.PORT}`);
});
