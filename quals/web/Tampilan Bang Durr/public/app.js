/*
 * app.js — Tampilan Bang Durr
 * Front-end kecil buat "type tester": memuat nilai fitur OpenType dari layanan
 * font dan menampilkannya di specimen. Nothing fancy.
 */
(function () {
  'use strict';

  var session = { sid: null, state: null };

  function post(url, body) {
    return fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body || {}),
    }).then(function (r) { return r.json(); });
  }

  function ensureSession() {
    if (session.sid) return Promise.resolve();
    return post('/api/session', {}).then(function (j) {
      if (!j.ok) throw new Error('service unavailable');
      session.sid = j.sid;
      session.state = j.state;
    });
  }

  // Panggil satu operasi feature-map. Menjaga urutan state token.
  // Respect rate limit: minimum 40ms antar operasi
  var lastOpTime = 0;
  function feature(type, args) {
    return ensureSession()
      .then(function () {
        var now = Date.now();
        var elapsed = now - lastOpTime;
        var waitTime = Math.max(0, 50 - elapsed); // ensure 50ms gap from last op
        return new Promise(function (resolve) {
          setTimeout(function () {
            lastOpTime = Date.now();
            resolve();
          }, waitTime);
        });
      })
      .then(function () {
        return post('/api/op', { sid: session.sid, state: session.state, type: type, args: args });
      })
      .then(function (j) {
        if (!j.ok) throw new Error(j.error || 'request failed');
        session.state = j.state;
        return j.result;
      });
  }

  // Muat 4 nilai styleset untuk sebuah "family" lalu render.
  // Sequential reads to respect rate limit
  function loadFamily(name) {
    var out = document.getElementById('values');
    out.textContent = 'memuat…';
    return feature('def_family', { name: name })
      .then(function () { return feature('get_handle', { name: name }); })
      .then(function (h) {
        var handle = h.handle;
        var results = [];
        // Sequential execution: read one by one with 50ms delay
        return [0, 1, 2, 3].reduce(function (acc, i) {
          return acc.then(function () {
            return feature('read_index', { handle: handle, i: i })
              .then(function (r) { results.push(r); });
          });
        }, Promise.resolve()).then(function () { return results; });
      })
      .then(function (rs) {
        var vals = rs.map(function (r) { return r.ok ? r.value : '—'; });
        out.textContent = '@styleset { ' + name + ': ' + vals.join(' ') + ' }';
      })
      .catch(function (e) { out.textContent = String(e.message || e); });
  }

  document.addEventListener('DOMContentLoaded', function () {
    var input = document.getElementById('family');
    var specimen = document.getElementById('specimen');
    var slider = document.getElementById('size');

    document.getElementById('apply').addEventListener('click', function () {
      var name = (input.value || 'Durr Display').trim().slice(0, 32);
      if (specimen && specimen.value) {
        document.getElementById('preview').textContent = specimen.value;
      }
      loadFamily(name);
    });

    if (slider) {
      slider.addEventListener('input', function () {
        document.getElementById('preview').style.fontSize = slider.value + 'px';
      });
    }

    // sesi disiapkan diam-diam biar tester langsung responsif
    ensureSession().catch(function () {});
  });
})();
