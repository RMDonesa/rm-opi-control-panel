// UI-only helpers for the metro-line theme. Reads the DOM that scripts.js
// already updates; never calls the backend or any device endpoint.
(function () {
  const STALE_MS = 5 * 60 * 1000;

  // 1. Current line: mirror the active tab into <body data-line> and the top bar.
  function syncLine() {
    const btn = document.querySelector('#control-panel .tab-link.active');
    if (!btn) return;
    const nav = btn.closest('.lines');
    if (nav) {
      const target = btn.offsetLeft - (nav.clientWidth - btn.offsetWidth) / 2;
      nav.scrollTo({ left: Math.max(0, target), behavior: 'smooth' });
    }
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

  // Plain-words summary of where power is going (tooltip / screen readers).
  function describeFlow(pv, batt, grid) {
    const parts = [];
    if (pv > 10) parts.push('Solar is producing');
    if (batt < -10) parts.push('battery is supplying the house');
    else if (batt > 10) parts.push(pv > 10 ? 'battery is charging' : 'battery is charging from the grid');
    if (grid > 10) parts.push('house is drawing from the grid');
    else if (grid < -10) parts.push('extra power is going to the grid');
    return parts.length ? parts.join(', ') + '.' : 'No power flowing.';
  }

  function syncLine1(line) {
    const pre = line.dataset.prefix;
    const pv = num(`${pre}-live-pv`);
    if (Number.isNaN(pv)) {
      if (line.dataset.state !== 'error') line.dataset.state = 'loading';
      return;
    }

    // Signs from the backend: battery + = charging, - = discharging; grid + = importing, - = exporting.
    const batt = num(`${pre}-live-battw`) || 0;
    const grid = num(`${pre}-live-grid`) || 0;
    const load = num(`${pre}-live-load`) || 0;
    const active = { pv: pv > 10, battery: Math.abs(batt) > 10, load: load > 10, grid: Math.abs(grid) > 10 };
    // Net power crossing each segment, + = moving right. Layout: Solar | Battery | House | Grid.
    const segs = {
      pv: pv,              // Solar -> rest of the line
      battery: pv - batt,  // solar left after charging, plus battery discharge, toward House (- = grid charging battery)
      load: -grid,         // House -> Grid when exporting, Grid -> House when importing
    };
    Object.entries(active).forEach(([k, on]) => {
      const st = line.querySelector(`[data-station="${k}"]`);
      if (!st) return;
      st.dataset.active = on ? 'true' : 'false';
      if (!(k in segs)) return;
      const w = segs[k];
      st.dataset.flow = w > 10 ? 'fwd' : w < -10 ? 'rev' : 'off';
      st.dataset.weak = Math.abs(w) < 150 ? 'true' : 'false';
    });
    line.title = describeFlow(pv, batt, grid);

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

    // 4. Light/Dark theme toggle (Dark default per PRODUCT.md)
    const root = document.documentElement;
    const btn = document.getElementById('theme-toggle');
    const applyTheme = (mode) => {
      if (mode === 'light') root.dataset.theme = 'light';
      else delete root.dataset.theme;
      const meta = document.querySelector('meta[name="theme-color"]');
      if (meta) meta.setAttribute('content', mode === 'light' ? '#f3f5f8' : '#0e1115');
      if (btn) {
        btn.textContent = mode === 'light' ? '☾' : '☀';
        btn.setAttribute('aria-label', mode === 'light' ? 'Switch to dark theme' : 'Switch to light theme');
      }
    };
    applyTheme(localStorage.getItem('opiTheme') === 'light' ? 'light' : 'dark');
    if (btn) {
      btn.addEventListener('click', () => {
        const next = root.dataset.theme === 'light' ? 'dark' : 'light';
        localStorage.setItem('opiTheme', next);
        applyTheme(next);
      });
    }
  });
})();
