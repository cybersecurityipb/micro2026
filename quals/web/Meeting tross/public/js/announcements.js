// public/js/announcements.js

(async function () {
  APP.requireSession();
  APP.paintIdentity();
  APP.wireLogout();

  const listEl = document.getElementById('list');

  const res = await APP.api('/api/v2/announcements');
  if (!res || !res.ok) {
    listEl.innerHTML =
      '<div class="empty-state"><div class="title">Could not load announcements</div>' +
      '<div class="desc">Please refresh the page to try again.</div></div>';
    return;
  }

  const items = await res.json();
  listEl.innerHTML = '';

  if (!items.length) {
    listEl.innerHTML =
      '<div class="empty-state"><div class="title">No announcements yet</div>' +
      '<div class="desc">Check back soon for company updates.</div></div>';
    return;
  }

  items
    .slice()
    .reverse()
    .forEach((a) => {
      const card = document.createElement('div');
      card.className = 'card announcement';
      card.innerHTML = `
        <div class="card-row">
          ${APP.avatarHtml(a.author, a.author.toLowerCase().includes('executive') ? 'executive' : 'it', 'size-md')}
          <div style="flex:1;">
            <h2>${APP.escapeHtml(a.title)}</h2>
            <div class="meta">${APP.escapeHtml(a.date)}<span class="sep">·</span>${APP.escapeHtml(a.author)}</div>
            <p style="margin:0; color:var(--ink-soft);">${APP.escapeHtml(a.body)}</p>
          </div>
        </div>
      `;
      listEl.appendChild(card);
    });
})();
