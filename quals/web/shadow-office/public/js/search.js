// public/js/search.js

(function () {
  APP.requireSession();
  APP.paintIdentity();
  APP.wireLogout();

  const DEPARTMENTS = ['executive', 'engineering', 'it', 'hr', 'finance', 'marketing', 'sales', 'operations'];

  const input = document.getElementById('q');
  const body = document.getElementById('results-body');
  const pillRow = document.getElementById('dept-pills');
  let activeFilter = null;
  let debounceTimer = null;

  // Seed search box from ?q= if arrived via the top bar search.
  const params = new URLSearchParams(window.location.search);
  if (params.get('q')) input.value = params.get('q');

  pillRow.innerHTML =
    `<span class="filter-pill active" data-dept="">All departments</span>` +
    DEPARTMENTS.map((d) => `<span class="filter-pill" data-dept="${d}">${d}</span>`).join('');

  pillRow.querySelectorAll('.filter-pill').forEach((pill) => {
    pill.addEventListener('click', () => {
      pillRow.querySelectorAll('.filter-pill').forEach((p) => p.classList.remove('active'));
      pill.classList.add('active');
      activeFilter = pill.dataset.dept || null;
      runSearch();
    });
  });

  async function runSearch() {
    const q = input.value.trim();
    const res = await APP.api(`/api/v2/employees/search?q=${encodeURIComponent(q)}`);
    if (!res || !res.ok) {
      body.innerHTML =
        '<tr><td colspan="4"><div class="empty-state"><div class="title">Could not load results</div></div></td></tr>';
      return;
    }
    const data = await res.json();
    let results = data.results;
    if (activeFilter) {
      results = results.filter((r) => r.department === activeFilter);
    }

    if (!results.length) {
      body.innerHTML =
        '<tr><td colspan="4"><div class="empty-state">' +
        '<div class="title">No matching employees</div>' +
        '<div class="desc">Try a different name, department, or job title.</div>' +
        '</div></td></tr>';
      return;
    }

    body.innerHTML = results
      .map(
        (r) => `
        <tr>
          <td>
            <div class="person-cell">
              ${APP.avatarHtml(r.name, r.department, 'size-sm')}
              <div>
                <div class="p-name">${APP.escapeHtml(r.name)}</div>
                <div class="p-id">${APP.escapeHtml(r.employee_id)}</div>
              </div>
            </div>
          </td>
          <td><span class="badge ${r.department === 'executive' ? 'exec' : ''}">${APP.escapeHtml(r.department)}</span></td>
          <td>${APP.escapeHtml(r.position)}</td>
          <td style="color:var(--ink-soft);">${APP.escapeHtml(r.email)}</td>
        </tr>`
      )
      .join('');
  }

  input.addEventListener('input', () => {
    clearTimeout(debounceTimer);
    debounceTimer = setTimeout(runSearch, 200);
  });

  runSearch();
})();
