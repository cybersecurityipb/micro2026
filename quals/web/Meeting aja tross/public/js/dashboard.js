// public/js/dashboard.js

(async function () {
  APP.requireSession();
  APP.paintIdentity();
  APP.wireLogout();

  const profile = APP.getProfile();
  if (profile) {
    const hour = new Date().getHours();
    const greeting = hour < 12 ? 'Good morning' : hour < 18 ? 'Good afternoon' : 'Good evening';
    document.getElementById('welcome-title').textContent =
      `${greeting}, ${profile.name.split(' ')[0]}`;
  }

  // Pull a fresh copy of the profile (source of truth is the server).
  const profileRes = await APP.api('/api/v2/profile');
  if (profileRes && profileRes.ok) {
    const p = await profileRes.json();
    document.querySelector('[data-profile-avatar]').innerHTML = APP.avatarHtml(
      p.name,
      p.department,
      'size-lg'
    );
    document.getElementById('profile-name').textContent = p.name;
    document.getElementById('profile-meta').innerHTML =
      `<span class="id-pill">${APP.escapeHtml(p.employee_id)}</span>` +
      `<span class="sep">·</span>${APP.escapeHtml(p.position)}` +
      `<span class="sep">·</span><span class="badge ${p.department === 'executive' ? 'exec' : ''}">${APP.escapeHtml(p.department)}</span>`;
    document.getElementById('profile-bio').textContent = p.bio || 'No bio added yet.';
  }

  const annRes = await APP.api('/api/v2/announcements');
  if (annRes && annRes.ok) {
    const list = await annRes.json();
    if (list.length) {
      const latest = list[list.length - 1];
      document.getElementById('latest-meta').textContent = `${latest.date} · ${latest.author}`;
      document.getElementById('latest-body').textContent = latest.body;
      document.querySelector('.card:last-child h2').textContent = latest.title;
    }
  }
})();
