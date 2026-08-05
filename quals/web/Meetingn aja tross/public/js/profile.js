// public/js/profile.js

(async function () {
  APP.requireSession();
  APP.paintIdentity();
  APP.wireLogout();

  async function loadProfile() {
    const res = await APP.api('/api/v2/profile');
    if (!res || !res.ok) return;
    const p = await res.json();

    document.querySelector('[data-profile-avatar]').innerHTML = APP.avatarHtml(
      p.name,
      p.department,
      'size-lg'
    );
    document.getElementById('p-name').textContent = p.name;
    document.getElementById('p-meta').innerHTML =
      `<span class="id-pill">${APP.escapeHtml(p.employee_id)}</span>` +
      `<span class="sep">·</span>${APP.escapeHtml(p.position)}`;
    document.getElementById('p-email').value = p.email;
    document.getElementById('p-department').value = p.department;
    document.getElementById('p-position').value = p.position;
    document.getElementById('phone').value = p.phone || '';
    document.getElementById('bio').value = p.bio || '';
  }

  document.getElementById('edit-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const successBanner = document.getElementById('success-banner');
    const errorBanner = document.getElementById('error-banner');
    successBanner.classList.remove('show');
    errorBanner.classList.remove('show');

    const phone = document.getElementById('phone').value;
    const bio = document.getElementById('bio').value;

    const res = await APP.api('/api/v2/profile/update', {
      method: 'PUT',
      body: JSON.stringify({ phone, bio }),
    });

    if (res && res.ok) {
      successBanner.classList.add('show');
    } else {
      errorBanner.textContent = 'We could not save your changes. Please try again.';
      errorBanner.classList.add('show');
    }
  });

  loadProfile();
})();
