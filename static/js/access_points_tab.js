// Access points tab: Ruijie access points and who is connected. View only. Backend: ruijie_wifi.py.
// States: loading, live, stale (last list kept, dimmed, with its time) and error.
(function () {
  'use strict';
  const REFRESH_MS = 60000;

  // dBm: closer to 0 is stronger.
  function signal(dbm) {
    if (dbm === null || dbm === undefined) return { text: '', level: '' };
    const [word, level] = dbm >= -60 ? ['Strong', 'ok'] : dbm >= -70 ? ['Good', 'ok'] : dbm >= -80 ? ['Weak', 'warn'] : ['Very weak', 'bad'];
    return { text: `${word} ${dbm} dBm`, level };
  }

  // Named devices first, by name; the rest by address, so 10.x.x.9 comes before 10.x.x.10.
  function sortUsers(users) {
    return [...users].sort((a, b) => (!a.name - !b.name) || a.name.localeCompare(b.name)
      || a.ip.localeCompare(b.ip, undefined, { numeric: true }));
  }

  function plural(n, word) { return `${n} ${word}${n === 1 ? '' : 's'}`; }

  function failText(code) {
    return {
      setup: 'The router password is not set. Add RUIJIE_PASSWORD to .env on the Orange Pi.',
      password: 'The router refused the saved password. Check RUIJIE_PASSWORD in .env. It is tried again after 10 minutes.',
      offline: 'The Ruijie router is not answering.',
    }[code] || 'Couldn\'t reach the dashboard.';
  }

  const model = { signal, sortUsers, plural, failText };
  if (typeof module !== 'undefined' && module.exports) { module.exports = model; return; }

  const $ = (id) => document.getElementById(id);
  const open = new Set(); // access points opened by the user, kept open on refresh
  let last = null;        // { data, at }: last good list
  let busy = false;

  function el(tag, cls, text) {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text !== undefined) n.textContent = text;
    return n;
  }

  function userRow(u) {
    const li = el('li', 'nas-ct ap-user');
    const name = el('span', 'nas-ct__name', u.name || 'No name');
    name.append(el('small', '', [u.ip, u.mac].filter(Boolean).join(' · ')));
    const detail = el('span', 'nas-ct__detail', u.wired ? 'Wired' : [u.ssid, u.band].filter(Boolean).join(' · '));
    const s = signal(u.signal);
    if (s.text) {
      const strength = el('small', '', s.text);
      strength.dataset.level = s.level;
      detail.append(strength);
    }
    li.append(name, detail);
    return li;
  }

  function group(key, title, state, peek, about, users) {
    const box = el('details', 'net-details');
    box.open = open.has(key);
    box.addEventListener('toggle', () => { if (box.open) open.add(key); else open.delete(key); });
    const summary = el('summary');
    const dot = el('span', 'nas-dot');
    dot.dataset.state = state;
    summary.append(dot, el('span', 'ap-title', title), el('span', 'net-details__peek', peek));
    const body = el('div', 'net-details__body');
    if (about) body.append(el('p', 'net-details__sub', about));
    const list = el('ul', 'nas-containers');
    list.append(...(users.length ? sortUsers(users).map(userRow) : [el('li', 'nas-help', 'No one is connected.')]));
    body.append(list);
    box.append(summary, body);
    return box;
  }

  function render(d) {
    const boxes = d.access_points.map((ap) => group(
      ap.sn, ap.name, ap.online ? 'on' : 'bad',
      ap.online ? plural(ap.users.length, 'user') : 'Offline',
      [ap.model, ap.ip, ...ap.channels].filter(Boolean).join(' · '), ap.users));
    if (d.other_users.length) boxes.push(group('other', 'Other devices', 'busy', plural(d.other_users.length, 'user'), '', d.other_users));
    $('ap-list').replaceChildren(...boxes);
  }

  function setState(state) {
    $('ap-list').dataset.state = state;
    const [dot, text] = { live: ['on', 'Online'], loading: ['busy', 'Checking…'], stale: ['bad', 'Old list'], error: ['bad', 'Not available'] }[state];
    $('ap-dot').dataset.state = dot;
    $('ap-state').textContent = text;
    $('ap-total').textContent = last ? `${plural(last.data.total_users, 'device')}` : '';
  }

  function fail(code) {
    setState(last ? 'stale' : 'error');
    $('ap-note').textContent = failText(code) + (last ? ` This list is from ${last.at.toLocaleTimeString()}.` : '');
  }

  function load() {
    if (busy) return;
    busy = true;
    fetch('/ruijie/overview')
      .then((r) => r.json())
      .then((d) => {
        if (d.status !== 'success') { fail(d.code); return; }
        last = { data: d, at: new Date() };
        render(d);
        setState('live');
        $('ap-note').textContent = '';
      })
      .catch(() => fail())
      .finally(() => { busy = false; });
  }

  window.loadAccessPointsTab = () => { if (!last) setState('loading'); load(); };
  setInterval(() => {
    const tab = $('access-points-tab');
    if (tab && !document.hidden && !tab.classList.contains('hidden')) load();
  }, REFRESH_MS);
})();
