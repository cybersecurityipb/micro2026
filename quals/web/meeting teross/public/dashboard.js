const clickedRefunds = new Set(); // client-side only "protection" - trivially bypassed via direct API calls

function showGlobalError(message) {
  const el = document.getElementById('global-error');
  el.textContent = message;
  el.hidden = false;
}

async function api(path, method = 'GET', body) {
  const res = await fetch(path, {
    method,
    headers: body ? { 'Content-Type': 'application/json' } : {},
    body: body ? JSON.stringify(body) : undefined,
    credentials: 'same-origin',
  });
  const data = await res.json().catch(() => ({}));
  return { ok: res.ok, status: res.status, data };
}

// Wrap every handler so a failure shows a visible message instead of
// silently doing nothing - if this ever fires, screenshot it, it tells us
// exactly what broke.
function safe(fn) {
  return async (...args) => {
    try {
      await fn(...args);
    } catch (err) {
      showGlobalError(`Something went wrong: ${err.message}`);
      console.error(err);
    }
  };
}

// ---------------------------------------------------------------------------
// Init / auth guard
// ---------------------------------------------------------------------------
async function init() {
  const { ok, data } = await api('/api/auth/me');
  if (!ok) {
    window.location.href = '/login';
    return;
  }
  document.getElementById('topbar-fullname').textContent = data.fullName || data.username;
  document.getElementById('topbar-username').textContent = '@' + data.username;
  document.getElementById('overview-username').textContent = '@' + data.username;
  document.getElementById('balance').textContent = data.balance;
  loadShop();
  loadHistory();
}

// ---------------------------------------------------------------------------
// Navigation
// ---------------------------------------------------------------------------
function goToPanel(panelId) {
  document.querySelectorAll('.panel').forEach((p) => { p.hidden = true; });
  document.getElementById(panelId).hidden = false;
  document.querySelectorAll('.nav-item').forEach((btn) => {
    btn.classList.toggle('active', btn.dataset.panel === panelId);
  });
  if (panelId === 'panel-history') loadHistory();
  if (panelId === 'panel-shop') loadShop();
}

// ---------------------------------------------------------------------------
// Wallet actions
// ---------------------------------------------------------------------------
async function refreshBalance() {
  const { data } = await api('/api/wallet/balance');
  document.getElementById('balance').textContent = data.balance;
}

async function transfer() {
  const resultEl = document.getElementById('xfer-result');
  const to = document.getElementById('xfer-to').value.trim();
  const amount = parseInt(document.getElementById('xfer-amount').value, 10);
  const { ok, data } = await api('/api/wallet/transfer', 'POST', { to, amount });
  resultEl.textContent = ok ? `Sent. Invoice #${data.invoiceId} created.` : data.error;
  if (ok) { refreshBalance(); loadHistory(); }
}

async function redeem() {
  const resultEl = document.getElementById('voucher-result');
  const code = document.getElementById('voucher-code').value.trim();
  const { ok, data } = await api('/api/voucher/redeem', 'POST', { code });
  resultEl.textContent = ok ? `Credited $${data.credited} to your balance.` : data.error;
  if (ok) refreshBalance();
}

async function loadShop() {
  const { data } = await api('/api/shop/items');
  const el = document.getElementById('shop-items');
  el.innerHTML = '';
  (data.items || []).forEach((item) => {
    const row = document.createElement('div');
    row.className = 'shop-item';
    const info = document.createElement('div');
    info.innerHTML = `<div class="shop-item-name">${item.name}</div><div class="shop-item-price">$${item.price}</div>`;
    const btn = document.createElement('button');
    btn.className = 'btn btn-primary btn-small';
    btn.textContent = 'Buy';
    btn.addEventListener('click', safe(() => purchase(item.id)));
    row.appendChild(info);
    row.appendChild(btn);
    el.appendChild(row);
  });
}

async function purchase(itemId) {
  const { ok, data } = await api('/api/shop/purchase', 'POST', { itemId });
  if (ok) {
    refreshBalance();
    if (data.flag) {
      const banner = document.createElement('div');
      banner.className = 'flag-banner';
      banner.textContent = data.flag;
      document.getElementById('shop-items').appendChild(banner);
    }
  } else {
    showGlobalError(data.error || 'Purchase failed');
  }
}

async function requestRefund(invoiceId, btn) {
  // Client-side guard only - does not exist server-side.
  if (clickedRefunds.has(invoiceId)) return;
  clickedRefunds.add(invoiceId);
  if (btn) btn.disabled = true;

  const { data } = await api('/api/wallet/refund', 'POST', { invoiceId });
  if (btn) btn.textContent = data.success ? 'Refunded' : 'Requested';
  refreshBalance();
  loadHistory();
}

async function loadHistory() {
  const { data } = await api('/api/wallet/history');
  const el = document.getElementById('history');
  el.innerHTML = '';
  const invoices = data.invoices || [];

  if (invoices.length === 0) {
    el.innerHTML = '<div class="ledger-empty">No transactions yet. Send a transfer to get started.</div>';
    return;
  }

  invoices.forEach((inv) => {
    const row = document.createElement('div');
    row.className = 'ledger-row';

    const ref = document.createElement('span');
    ref.className = 'ledger-ref';
    ref.textContent = `INV-${String(inv.id).padStart(6, '0')}`;

    const desc = document.createElement('span');
    desc.className = 'ledger-desc';
    desc.innerHTML = `${inv.type === 'transfer' ? 'Transfer to' : inv.type} <span class="to">${inv.recipient || '—'}</span>`;

    const status = document.createElement('span');
    const badge = document.createElement('span');
    badge.className = `badge badge-${inv.status}`;
    badge.textContent = inv.status;
    status.appendChild(badge);

    const amount = document.createElement('span');
    amount.className = 'ledger-amount';
    amount.textContent = `$${inv.amount}`;

    const action = document.createElement('span');
    if (inv.type === 'transfer') {
      const btn = document.createElement('button');
      btn.className = 'btn btn-outline btn-small';
      btn.textContent = 'Request refund';
      btn.addEventListener('click', safe(() => requestRefund(inv.id, btn)));
      if (clickedRefunds.has(inv.id)) { btn.disabled = true; btn.textContent = 'Requested'; }
      action.appendChild(btn);
    }

    row.appendChild(ref);
    row.appendChild(desc);
    row.appendChild(status);
    row.appendChild(amount);
    row.appendChild(action);
    el.appendChild(row);
  });
}

// ---------------------------------------------------------------------------
// Wiring
// ---------------------------------------------------------------------------
window.addEventListener('error', (e) => {
  showGlobalError(`Script error: ${e.message}`);
});

document.addEventListener('DOMContentLoaded', () => {
  document.getElementById('transfer-btn').addEventListener('click', safe(transfer));
  document.getElementById('redeem-btn').addEventListener('click', safe(redeem));
  document.getElementById('refresh-history-btn').addEventListener('click', safe(loadHistory));

  document.querySelectorAll('.nav-item').forEach((btn) => {
    btn.addEventListener('click', () => goToPanel(btn.dataset.panel));
  });
  document.querySelectorAll('.quick-action').forEach((btn) => {
    btn.addEventListener('click', () => goToPanel(btn.dataset.goto));
  });

  safe(init)();
});
