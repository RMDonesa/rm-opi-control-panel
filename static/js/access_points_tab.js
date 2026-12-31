// Access points tab: Ruijie access points and who is connected, reconnect and restart.
// Backend: ruijie_wifi.py (reads), ruijie_actions.py (reconnect, restart), ruijie_seen.py (last signals).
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

  function ago(seconds) {
    if (seconds < 90) return 'just now';
    if (seconds < 5400) return `${Math.round(seconds / 60)} min ago`;
    return seconds < 129600 ? `${Math.round(seconds / 3600)} h ago` : `${Math.round(seconds / 86400)} days ago`;
  }

  // The usual signal on the other access point. 10 dB is the gap the router itself uses for moving a
  // device; fewer than 3 readings there could be luck, so they are shown but not called better.
  function compare(user) {
    const e = user.elsewhere;
    if (!e || user.signal === null) return null;
    const here = user.average === undefined ? user.signal : user.average;
    return { better: e.readings >= 3 && e.signal - here >= 10, text: `${e.name}: ${e.signal} dBm, ${ago(e.age)}` };
  }

  // Everyone who should try the other access point, biggest gain first.
  function betterElsewhere(accessPoints) {
    const gain = (u) => u.elsewhere.signal - u.signal;
    return accessPoints.flatMap((ap) => ap.users).filter((u) => (compare(u) || {}).better).sort((a, b) => gain(b) - gain(a));
  }

  function confirmText(kind, item) {
    if (kind === 'reconnect') return `Reconnect "${item.name || item.ip || item.mac}"?\n\nIt loses Wi-Fi for about 15 to 30 seconds, then joins again by itself. The device chooses the access point.`;
    const count = plural(item.users.length, 'connected device');
    return `Restart ${item.name}?\n\n${count} will lose the connection for a few minutes.`
      + (item.main ? '\n\nThis is the MAIN access point. This list stops working until it is back, and the other access point may be affected too.' : '');
  }

  function failText(code) {
    return {
      setup: 'The router password is not set. Add RUIJIE_PASSWORD to .env on the Orange Pi.',
      password: 'The router refused the saved password. Check RUIJIE_PASSWORD in .env. It is tried again after 10 minutes.',
      offline: 'The Ruijie router is not answering.',
    }[code] || 'Couldn\'t reach the dashboard.';
  }

  const model = { signal, sortUsers, plural, ago, compare, betterElsewhere, confirmText, failText };
  if (typeof module !== 'undefined' && module.exports) { module.exports = model; return; }

  const $ = (id) => document.getElementById(id);
  const open = new Set(); // access points opened by the user, kept open on refresh
  let last = null;        // { data, at }: last good list
  let busy = false;
  let acting = false;

  function el(tag, cls, text) {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text !== undefined) n.textContent = text;
    return n;
  }

  function actionButton(text, onclick) {
    const b = el('button', 'btn', text);
    b.type = 'button';
    b.addEventListener('click', onclick);
    return b;
  }

  function act(kind, item, body) {
    if (acting || !window.confirm(confirmText(kind, item))) return;
    acting = true;
    const name = item.name || item.ip || item.mac;
    say(kind === 'reconnect' ? `Disconnecting ${name}…` : `Restarting ${name}…`);
    fetch('/ruijie/action', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ action: kind, ...body }),
    })
      .then((r) => r.json())
      .then((d) => {
        if (d.status !== 'success') { say(d.code === 'offline' ? `No clear answer from the router. ${name} may or may not have been ${kind === 'reconnect' ? 'disconnected; it is let back in by itself' : 'restarted'}.` : d.message || 'It did not work.', true); return; }
        say(kind === 'reconnect' ? `${name} was disconnected. It can join again in about ${d.seconds} seconds.` : `${name} is restarting. This takes a few minutes.`);
        [3000, 25000, 45000].forEach((ms) => setTimeout(load, ms));
      })
      .catch(() => say(`Couldn't reach the dashboard. ${name} may or may not have been changed.`, true))
      .finally(() => { acting = false; });
  }

  function say(text, bad) {
    $('ap-action').textContent = text;
    $('ap-action').dataset.level = bad ? 'bad' : '';
  }

  // A device the router has not let back in yet must not go unnoticed, also when the list fails.
  function renderLate(d) {
    const late = (d.reconnecting || []).filter((r) => r.late).map((r) => r.name);
    $('ap-late').textContent = late.length ? `Still blocked: ${late.join(', ')}. The dashboard keeps trying to let it back in. If this stays, remove it from the blocklist on the router's own page.` : '';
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
    const other = compare(u);
    if (other) name.append(el('small', other.better ? 'ap-better' : '', `${other.better ? 'Was better on ' : 'Last on '}${other.text}`));
    li.append(name, detail);
    if (!u.wired && u.mac) {
      const b = actionButton('Reconnect', () => act('reconnect', u, { mac: u.mac }));
      b.setAttribute('aria-label', `Reconnect ${u.name || u.ip || u.mac}`);
      b.disabled = (last.data.reconnecting || []).some((r) => r.mac === u.mac.toLowerCase());
      li.append(b);
    }
    return li;
  }

  function group(key, title, state, peek, about, users, ap) {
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
    if (ap && ap.online) {
      const b = actionButton('Restart access point', () => act('restart', ap, { sn: ap.sn }));
      b.classList.add('ap-restart');
      b.disabled = (last.data.restarting || []).includes(ap.sn);
      if (b.disabled) b.textContent = 'Restarted a moment ago';
      body.append(b);
    }
    box.append(summary, body);
    return box;
  }

  function render(d) {
    const boxes = d.access_points.map((ap) => group(
      ap.sn, ap.name, ap.online ? 'on' : 'bad',
      ap.online ? plural(ap.users.length, 'user') : 'Offline',
      [ap.model, ap.ip, ...ap.channels].filter(Boolean).join(' · '), ap.users, ap));
    if (d.other_users.length) boxes.push(group('other', 'Other devices', 'busy', plural(d.other_users.length, 'user'), '', d.other_users));
    const better = betterElsewhere(d.access_points);
    if (better.length) {
      const box = el('section', 'ap-suggest');
      box.append(el('h3', '', `${plural(better.length, 'device')} had a better signal on another access point`),
        el('p', 'net-details__sub', 'Reconnect lets the device choose again. If it stays, it may have moved.'));
      const list = el('ul', 'nas-containers');
      list.append(...better.map(userRow));
      box.append(list);
      boxes.unshift(box);
    }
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
        renderLate(d);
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
