// public/js/app-core.js
//
// Shared utilities loaded on every authenticated page.

const APP = (function () {
  const TOKEN_KEY = 'nb_session_token';
  const PROFILE_KEY = 'nb_session_profile';

  function getToken() {
    return localStorage.getItem(TOKEN_KEY);
  }

  function getProfile() {
    try {
      return JSON.parse(localStorage.getItem(PROFILE_KEY) || 'null');
    } catch (e) {
      return null;
    }
  }

  function setSession(token, profile) {
    localStorage.setItem(TOKEN_KEY, token);
    localStorage.setItem(PROFILE_KEY, JSON.stringify(profile));
  }

  function clearSession() {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(PROFILE_KEY);
  }

  function requireSession() {
    if (!getToken()) {
      window.location.href = '/index.html';
    }
  }

  async function api(path, options = {}) {
    const headers = Object.assign(
      { 'Content-Type': 'application/json' },
      options.headers || {}
    );
    const token = getToken();
    if (token) headers.Authorization = `Bearer ${token}`;

    const res = await fetch(path, { ...options, headers });

    if (res.status === 401) {
      clearSession();
      window.location.href = '/index.html';
      return null;
    }

    return res;
  }

  // ---------------------------------------------------------------------
  // Avatar helpers — the department-coded initials chip used throughout
  // the app (top bar, directory table, profile header).
  // ---------------------------------------------------------------------

  const KNOWN_DEPARTMENTS = [
    'executive',
    'it',
    'hr',
    'engineering',
    'finance',
    'marketing',
    'operations',
    'sales',
  ];

  function initials(name) {
    if (!name) return '?';
    const parts = name.trim().split(/\s+/);
    const first = parts[0]?.[0] || '';
    const last = parts.length > 1 ? parts[parts.length - 1][0] : '';
    return (first + last).toUpperCase();
  }

  function deptClass(department) {
    const d = (department || '').toLowerCase();
    return KNOWN_DEPARTMENTS.includes(d) ? `dept-${d}` : 'dept-operations';
  }

  function avatarHtml(name, department, size) {
    const sizeClass = size || 'size-md';
    return (
      `<span class="avatar ${sizeClass} ${deptClass(department)}" title="${escapeHtml(name || '')}">` +
      `${escapeHtml(initials(name))}</span>`
    );
  }

  function escapeHtml(str) {
    const div = document.createElement('div');
    div.textContent = str == null ? '' : String(str);
    return div.innerHTML;
  }

  function paintIdentity() {
    const profile = getProfile();
    if (!profile) return;

    const nameEl = document.querySelector('[data-user-name]');
    const deptEl = document.querySelector('[data-user-dept]');
    const avatarEl = document.querySelector('[data-user-avatar]');

    if (nameEl) nameEl.textContent = profile.name;
    if (deptEl) deptEl.textContent = profile.department;
    if (avatarEl) {
      avatarEl.innerHTML = avatarHtml(profile.name, profile.department, 'size-md');
    }
  }

  // ---------------------------------------------------------------------
  // Internal: bulk employee export, used by the board reporting backup
  // tool (see migration-tools repo). Kept here so the nightly export
  // cron job's browser-based fallback still has something to call if the
  // headless runner is down. Not wired into any page UI — there is no
  // reason for a regular portal user to ever trigger this from the app.
  // ---------------------------------------------------------------------
  async function exportAllUsersBackup() {
    const res = await api('/api/v2/users/export');
    if (!res) return null;
    return res.json();
  }

  function wireLogout() {
    const link = document.getElementById('logout-link');
    if (link) {
      link.addEventListener('click', (e) => {
        e.preventDefault();
        clearSession();
        window.location.href = '/index.html';
      });
    }
    const menu = document.getElementById('user-menu-trigger');
    if (menu) {
      menu.addEventListener('click', (e) => {
        e.preventDefault();
        clearSession();
        window.location.href = '/index.html';
      });
    }
  }

  return {
    getToken,
    getProfile,
    setSession,
    clearSession,
    requireSession,
    api,
    paintIdentity,
    avatarHtml,
    initials,
    deptClass,
    escapeHtml,
    wireLogout,
    exportAllUsersBackup,
  };
})();
