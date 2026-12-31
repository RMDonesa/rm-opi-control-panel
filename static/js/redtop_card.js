// Redtop card on Home, for admins. Backend: /api/redtop in redtop_watch.py. Only shows, controls nothing.
// States: loading, live, stale (last numbers dimmed, with their time), offline and error.
(function () {
  'use strict';
  const REFRESH_MS = 30000;
  const OLD = 600; // seconds
  const STATES = {
    online: ['on', 'Online'],
    panel_down: ['bad', 'The Orange Pi is not answering'],
    router_down: ['bad', 'The router is not answering home'],
    unreachable: ['bad', 'Cannot be reached'],
    unknown: ['busy', 'Not known: home has no internet'],
    checking: ['busy', 'Checking…'],
  };

  // RouterOS writes uptime as 1w5d3h2m1s.
  function uptime(text) {
    const n = (unit) => Number((String(text || '').match(new RegExp(`(\\d+)${unit}(?![a-z])`)) || [])[1] || 0);
    const days = n('w') * 7 + n('d');
    if (!text) return 'not known';
    if (days) return `${days} d ${n('h')} h`;
    return n('h') ? `${n('h')} h ${n('m')} min` : `${n('m')} min`;
  }

  function time(ago, now) {
    const at = new Date(now - ago * 1000);
    const clock = at.toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' });
    return ago < 72000 ? clock : `${at.toLocaleDateString([], { month: 'short', day: 'numeric' })}, ${clock}`;
  }

  // d: the last good answer or null. late: seconds since it came. failed: the newest request failed.
  function model(d, late, failed, now) {
    if (!d) return failed
      ? { dot: 'busy', text: 'Not known', note: 'Couldn\'t reach the dashboard. Trying again.', users: '--', uptime: '--', data: 'error' }
      : { dot: 'busy', text: 'Checking…', note: '', users: '--', uptime: '--', data: 'loading' };
    const checked = d.checked_ago === null ? null : d.checked_ago + late;
    const stale = failed || (checked !== null && checked > OLD);
    let [dot, text] = STATES[d.state] || STATES.unknown;
    if (stale) { dot = 'busy'; text = 'Not known'; }
    else if (d.down_ago !== null && d.down_ago !== undefined) text += ` since ${time(d.down_ago + late, now)}`;

    const n = d.numbers;
    const age = n ? n.ago + late : 0;
    const known = (v) => (v === null || v === undefined || v === '' ? 'not known' : String(v));
    const waiting = d.state === 'online' && !stale ? '…' : 'not known';
    const old = Boolean(n) && (stale || age > OLD || d.state === 'router_down' || d.state === 'unreachable' || d.state === 'unknown');
    let note = '';
    if (stale) note = `${failed ? 'Couldn\'t reach the dashboard.' : 'The check at home has stopped.'} Last checked at ${checked === null ? '--' : time(checked, now)}.`;
    else if (old) note = `Numbers are from ${time(age, now)}.`;
    return { dot, text, note, users: n ? known(n.users) : waiting, uptime: n ? uptime(n.uptime) : waiting, data: old || stale ? 'stale' : 'live' };
  }

  const api = { uptime, model };
  if (typeof module !== 'undefined' && module.exports) { module.exports = api; return; }

  const $ = (id) => document.getElementById(id);
  let last = null; // { data, at }
  let failed = false;
  let busy = false;

  function paint() {
    const now = Date.now();
    const m = model(last && last.data, last ? Math.round((now - last.at) / 1000) : 0, failed, now);
    $('rt-card').dataset.state = m.data;
    $('rt-dot').dataset.state = m.dot;
    const set = (id, text) => { if ($(id).textContent !== text) $(id).textContent = text; };
    set('rt-state', m.text);
    set('rt-users', m.users);
    set('rt-uptime', m.uptime);
    set('rt-note', m.note);
    if (last) $('rt-open').href = last.data.panel;
    $('rt-open').hidden = !last;
  }

  function load() {
    const home = $('member-panel-tab');
    if (document.hidden || !home || home.classList.contains('hidden') || localStorage.getItem('userRole') !== 'admin') {
      if (localStorage.getItem('userRole') !== 'admin' && $('rt-card')) $('rt-card').hidden = true;
      return;
    }
    $('rt-card').hidden = false;
    if (busy) return;
    busy = true;
    const stop = new AbortController();
    const timer = setTimeout(() => stop.abort(), 15000);
    fetch('/api/redtop', { signal: stop.signal })
      .then((r) => {
        if (r.status === 403) { last = null; $('rt-card').hidden = true; return; } // looking as a member
        if (!r.ok) throw new Error(String(r.status));
        return r.json().then((data) => {
          const first = !last;
          last = { data, at: Date.now() };
          failed = false;
          if (first && !data.numbers && data.state === 'online') setTimeout(load, 4000); // being read right now
        });
      })
      .catch(() => { failed = true; })
      .finally(() => { clearTimeout(timer); busy = false; paint(); });
  }

  document.addEventListener('DOMContentLoaded', () => {
    load();
    setInterval(load, REFRESH_MS);
    document.addEventListener('visibilitychange', load);
    new MutationObserver(load).observe($('member-panel-tab'), { attributes: true, attributeFilter: ['class'] });
  });
})();
