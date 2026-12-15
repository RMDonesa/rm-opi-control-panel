// "Where alerts go" table on the Alerts tab. Backend: /api/alert_routes in alert_routes.py (admins only).
// Each alert: TTS / Pushover / Telegram / ntfy boxes, and for ntfy Family or Admin only. Changes save at once.
(function () {
  'use strict';
  const CHANNELS = [['tts', 'TTS'], ['pushover', 'Pushover'], ['telegram', 'Telegram'], ['ntfy', 'ntfy']];
  const $ = (id) => document.getElementById(id);
  let routes = {};

  async function call(url, body) {
    const r = await fetch(url, body && {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body),
    });
    const data = await r.json().catch(() => ({}));
    if (!r.ok && !data.results) throw new Error(data.message || `Server error ${r.status}`);
    return data;
  }

  const say = (text, bad) => {
    const el = $('aroute-feedback');
    el.textContent = text;
    el.dataset.level = bad ? 'bad' : '';
  };

  function el(tag, cls, text) {
    const node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text) node.textContent = text;
    return node;
  }

  function box(alert, key, label, checked, disabled) {
    const wrap = el('label', 'aroute__chip');
    const input = el('input');
    input.type = 'checkbox';
    input.checked = checked;
    input.disabled = disabled;
    input.dataset.alert = alert.id;
    input.dataset.key = key;
    input.setAttribute('aria-label', `${alert.name}: ${label}`);
    wrap.append(input, el('span', '', label));
    if (disabled) wrap.title = 'The siren always sounds';
    return wrap;
  }

  function audience(alert, route) {
    const group = el('div', 'aroute__aud');
    group.setAttribute('role', 'radiogroup');
    group.setAttribute('aria-label', `${alert.name}: who gets ntfy`);
    [['family', 'Family', false], ['admin', 'Admin only', true]].forEach(([value, label, admin]) => {
      const wrap = el('label', 'aroute__seg');
      const input = el('input');
      input.type = 'radio';
      input.name = `aud-${alert.id}`;
      input.value = value;
      input.checked = route.admin === admin;
      input.disabled = !route.ntfy;
      input.dataset.alert = alert.id;
      input.dataset.key = 'admin';
      wrap.append(input, el('span', '', label));
      group.append(wrap);
    });
    return group;
  }

  function row(alert) {
    const route = routes[alert.id];
    const item = el('li', 'aroute__row');
    item.dataset.alert = alert.id;
    const name = el('div', 'aroute__name', alert.name);
    name.append(el('small', '', alert.hint));
    const boxes = el('div', 'aroute__chips');
    CHANNELS.forEach(([key, label]) => boxes.append(box(alert, key, label, route[key], key === 'tts' && !alert.tts)));
    const test = el('button', 'aroute__test', 'Test');
    test.type = 'button';
    test.dataset.test = alert.id;
    test.setAttribute('aria-label', `Test ${alert.name}`);
    const opts = el('div', 'aroute__opts');
    opts.append(boxes, audience(alert, route));
    item.append(name, test, opts);
    return item;
  }

  function render(groups) {
    const list = $('aroute-list');
    list.replaceChildren();
    groups.forEach((group) => {
      const section = el('section', 'aroute__group');
      section.append(el('h4', '', group.name));
      const ul = el('ul');
      group.alerts.forEach((alert) => ul.append(row(alert)));
      section.append(ul);
      list.append(section);
    });
  }

  async function load() {
    say('Loading...');
    try {
      const data = await call('/api/alert_routes');
      routes = data.routes;
      render(data.groups);
      say('');
    } catch (err) {
      $('aroute-list').replaceChildren();
      say(`Could not load: ${err.message}`, true);
    }
  }

  async function save(input) {
    const id = input.dataset.alert;
    const key = input.dataset.key;
    const value = key === 'admin' ? input.value === 'admin' : input.checked;
    const row = input.closest('.aroute__row');
    row.querySelectorAll('input').forEach((i) => { i.disabled = true; });
    say('Saving...');
    try {
      const data = await call('/api/alert_routes', { [id]: { [key]: value } });
      routes = data.routes;
      say('Saved.');
    } catch (err) {
      say(`Not saved: ${err.message}`, true);
    }
    const fresh = routes[id];
    row.querySelectorAll('input').forEach((i) => {
      if (i.dataset.key === 'admin') {
        i.checked = fresh.admin === (i.value === 'admin');
        i.disabled = !fresh.ntfy;
      } else {
        i.checked = fresh[i.dataset.key];
        i.disabled = i.closest('.aroute__chip').title !== '';
      }
    });
  }

  async function test(button) {
    button.disabled = true;
    say('Sending test...');
    try {
      const data = await call('/api/alert_routes/test', { alert: button.dataset.test });
      const parts = Object.entries(data.results || {}).map(([k, v]) => `${k}: ${v}`);
      say(parts.length ? parts.join(' · ') : 'Test sent.', data.status !== 'success');
    } catch (err) {
      say(`Test failed: ${err.message}`, true);
    }
    button.disabled = false;
  }

  document.addEventListener('DOMContentLoaded', () => {
    const tab = $('alerts-tab'), card = $('aroute-card');
    if (!tab || !card) return;
    card.addEventListener('change', (e) => { if (e.target.dataset.key) save(e.target); });
    card.addEventListener('click', (e) => { if (e.target.dataset.test) test(e.target); });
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
