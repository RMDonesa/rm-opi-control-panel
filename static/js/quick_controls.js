// Home → Quick controls: ON lights green / OFF lights red from the device's real state.
// State comes from /api/quick_controls (read-only); switching goes to /send_tuya_command.
(function () {
  const POLL_MS = 10000;
  const RECHECK_MS = 1200;
  const NOTES = { loading: 'Checking…', unknown: 'No answer' };

  const keyOf = (id, dp) => `${id}|${dp}`;
  // true → 'on', false → 'off', anything else → 'unknown'
  const stateOf = (on) => (on === true ? 'on' : on === false ? 'off' : 'unknown');

  function paint(row, state, note) {
    row.el.dataset.state = state;
    row.on.setAttribute('aria-pressed', String(state === 'on'));
    row.off.setAttribute('aria-pressed', String(state === 'off'));
    row.note.textContent = note === undefined ? (NOTES[state] || '') : note;
  }

  if (typeof module !== 'undefined') module.exports = { stateOf, paint, keyOf };
  if (typeof document === 'undefined') return;

  let rows = new Map();
  let polling = false;
  const isHome = () => typeof isTabVisible === 'function' && isTabVisible('member-panel-tab');
  const wait = (ms) => new Promise((r) => setTimeout(r, ms));

  async function getStates(freshId) {
    const r = await fetch('/api/quick_controls' + (freshId ? `?fresh=${encodeURIComponent(freshId)}` : ''));
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    return (await r.json()).states || [];
  }

  async function poll() {
    if (polling || !rows.size || !isHome()) return;
    polling = true;
    const asked = rows;
    const taps = new Map([...rows].map(([k, row]) => [k, row.taps]));
    // Skip a row tapped since we asked: this reading may be older than the tap.
    const current = (k, row) => row && !row.busy && row.taps === taps.get(k);
    try {
      const states = await getStates();
      states.forEach((s) => {
        const k = keyOf(s.id, s.dp);
        if (current(k, asked.get(k))) paint(asked.get(k), stateOf(s.on));
      });
    } catch (e) {
      asked.forEach((row, k) => { if (current(k, row)) paint(row, 'unknown', 'Panel not reachable'); });
    } finally {
      polling = false;
      if (asked !== rows) poll();
    }
  }

  async function press(row, d, want) {
    if (row.busy) return;
    row.busy = true;
    row.taps += 1;
    const btn = want ? row.on : row.off;
    const before = row.el.dataset.state;
    row.on.disabled = row.off.disabled = true;
    btn.classList.add('is-busy');
    row.note.textContent = '';
    try {
      const r = await fetch('/send_tuya_command', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ device_id: d.id, dps: { [d.dp]: want } })
      });
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      let state = 'unknown';
      try {
        for (let i = 0; i < 2; i++) {
          if (i) await wait(RECHECK_MS);
          const hit = (await getStates(d.id)).find((s) => keyOf(s.id, s.dp) === keyOf(d.id, d.dp));
          state = stateOf(hit && hit.on);
          if (state === stateOf(want)) break;
        }
      } catch (e) { state = 'unknown'; }
      paint(row, state, state !== 'unknown' && state !== stateOf(want) ? 'Did not switch' : undefined);
    } catch (e) {
      paint(row, before, 'Command failed');
    } finally {
      btn.classList.remove('is-busy');
      row.on.disabled = row.off.disabled = false;
      row.busy = false;
    }
  }

  function buildRow(d) {
    const make = (tag, cls, text) => {
      const el = document.createElement(tag);
      el.className = cls;
      if (text) el.textContent = text;
      return el;
    };
    const row = { el: make('div', 'qsw'), busy: false, taps: 0 };
    const label = make('span', 'qsw__label');
    row.note = make('small', 'qsw__note');
    row.note.setAttribute('role', 'status');
    label.append(make('span', 'qsw__name', d.name), row.note);
    const pair = make('div', 'qsw__pair');
    [['on', 'ON', true], ['off', 'OFF', false]].forEach(([key, text, want]) => {
      const b = make('button', `qsw__btn qsw__btn--${key}`, text);
      b.type = 'button';
      b.setAttribute('aria-label', `${d.name} ${key}`);
      b.addEventListener('click', () => press(row, d, want));
      row[key] = b;
      pair.append(b);
    });
    row.el.append(label, pair);
    paint(row, 'loading');
    return row;
  }

  window.renderMemberTuyaGrid = function () {
    const box = document.getElementById('member-tuya-grid');
    if (!box) return;
    const devices = currentAppSettings.member_tuya_devices || [];
    rows = new Map();
    box.textContent = '';
    if (!devices.length) {
      box.innerHTML = '<p class="text-gray-400 text-sm">No devices assigned to your account.</p>';
      return;
    }
    devices.forEach((d) => {
      const row = buildRow(d);
      rows.set(keyOf(d.id, d.dp), row);
      box.append(row.el);
    });
    poll();
  };
  window.refreshQuickControls = poll;

  setInterval(poll, POLL_MS);
  document.addEventListener('visibilitychange', poll);
})();
