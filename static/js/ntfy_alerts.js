// Phone notifications card on the Alerts tab. Backend: /api/ntfy in ntfy_alerts.py (admins only).
(function () {
  'use strict';
  const $ = (id) => document.getElementById(id);
  const boxes = () => document.querySelectorAll('#ntfy-card [data-ntfy]');

  async function call(url, body) {
    const r = await fetch(url, body && {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body),
    });
    const data = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(data.message || `Server error ${r.status}`);
    return data;
  }

  function state(text, level) {
    $('ntfy-state').textContent = text;
    $('ntfy-state').dataset.level = level;
  }
  const say = (text) => { $('ntfy-feedback').textContent = text; };
  const enable = (on) => document.querySelectorAll('#ntfy-card input, #ntfy-card button')
    .forEach((el) => { el.disabled = !on; });

  async function load() {
    state('Checking...', '');
    try {
      const data = await call('/api/ntfy');
      boxes().forEach((box) => { box.checked = data.switches[box.dataset.ntfy]; });
      enable(true);
      if (!data.configured) state('Not set up yet', 'warn');
      else if (!data.online) state('NAS server not answering', 'bad');
      else state('Connected', 'ok');
    } catch (err) {
      enable(false);
      state(`Could not load: ${err.message}`, 'bad');
    }
  }

  async function save(box) {
    box.disabled = true;
    say('Saving...');
    try {
      await call('/api/ntfy', { [box.dataset.ntfy]: box.checked });
      say('Saved.');
    } catch (err) {
      box.checked = !box.checked;
      say(`Not saved: ${err.message}`);
    }
    box.disabled = false;
  }

  async function test(button) {
    button.disabled = true;
    say('Sending test...');
    try {
      await call('/api/ntfy/test', { category: button.dataset.ntfyTest });
      say('Test sent. Check your phone.');
    } catch (err) {
      say(`Test failed: ${err.message}`);
    }
    button.disabled = false;
  }

  document.addEventListener('DOMContentLoaded', () => {
    const tab = $('alerts-tab'), card = $('ntfy-card');
    if (!tab || !card) return;
    card.addEventListener('change', (e) => { if (e.target.dataset.ntfy) save(e.target); });
    card.addEventListener('click', (e) => { if (e.target.dataset.ntfyTest) test(e.target); });
    let shown = false;
    const check = () => {
      const now = !tab.classList.contains('hidden');
      if (now && !shown) load();
      shown = now;
    };
    new MutationObserver(check).observe(tab, { attributes: true, attributeFilter: ['class'] });
    check();
  });
}());
