// UI-only helpers for the metro-line theme. Reads the DOM that scripts.js
// already updates; never calls the backend or any device endpoint.
(function () {
  const STALE_MS = 5 * 60 * 1000;

  // 1. Current line: mirror the active tab into <body data-line> and the top bar.
  function syncLine() {
    const btn = document.querySelector('#control-panel .tab-link.active');
    if (!btn) return;
    btn.scrollIntoView({ block: 'nearest', inline: 'center' });
    document.body.dataset.line = btn.dataset.line || 'home';
    const here = document.getElementById('topbar-here');
    if (here) here.textContent = btn.textContent.trim();
  }

  // 2. Clock in the top bar (Asia/Manila, same as the house).
  function tickClock() {
    const el = document.getElementById('topbar-clock');
    if (!el) return;
    const now = new Date();
    el.dateTime = now.toISOString();
    el.textContent = now.toLocaleTimeString('en-PH', { hour: 'numeric', minute: '2-digit', timeZone: 'Asia/Manila' });
  }

  // 3. Power lines (Home + Solar): stations light up when energy flows through
  //    them; each line shows loading, stale and live states.
  const num = (id) => {
    const el = document.getElementById(id);
    if (!el) return NaN;
    return parseFloat(String(el.textContent).replace(/,/g, ''));
  };
  const seen = new Map(); // line id -> { stamp, changedAt }

  function syncLine1(line) {
    const pre = line.dataset.prefix;
    const pv = num(`${pre}-live-pv`);
    if (Number.isNaN(pv)) { line.dataset.state = 'loading'; return; }

    const active = {
      pv: pv > 10,
      battery: Math.abs(num(`${pre}-live-battw`)) > 10,
      load: num(`${pre}-live-load`) > 10,
      grid: num(`${pre}-live-grid`) > 10,
    };
    Object.entries(active).forEach(([k, on]) => {
      const st = line.querySelector(`[data-station="${k}"]`);
      if (st) st.dataset.active = on ? 'true' : 'false';
    });

    const stamp = (document.getElementById(line.dataset.stamp) || {}).textContent || '';
    const rec = seen.get(line.id) || { stamp: null, changedAt: 0 };
    if (stamp !== rec.stamp) { rec.stamp = stamp; rec.changedAt = Date.now(); seen.set(line.id, rec); }
    const stale = Date.now() - rec.changedAt > STALE_MS;
    line.dataset.state = stale ? 'stale' : 'live';

    const noteId = `${line.id}-note`;
    let note = document.getElementById(noteId);
    if (stale && !note) {
      note = document.createElement('p');
      note.id = noteId;
      note.className = 'powerline-note';
      note.textContent = 'No new reading from the inverter for over 5 minutes. Values may be old.';
      line.after(note);
    } else if (!stale && note) {
      note.remove();
    }
  }
  const syncPower = () => document.querySelectorAll('.powerline[data-prefix]').forEach(syncLine1);

  document.addEventListener('DOMContentLoaded', () => {
    const nav = document.querySelector('#control-panel .lines');
    if (nav) new MutationObserver(syncLine).observe(nav, { subtree: true, attributes: true, attributeFilter: ['class'] });
    syncLine();
    tickClock();
    setInterval(tickClock, 30 * 1000);

    document.querySelectorAll('.powerline[data-prefix]').forEach((line) =>
      new MutationObserver(syncPower).observe(line, { subtree: true, childList: true, characterData: true }));
    setInterval(syncPower, 30 * 1000);
    syncPower();
  });
})();
