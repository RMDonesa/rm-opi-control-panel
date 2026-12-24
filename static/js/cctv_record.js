/* Record button on every CCTV camera, grid and fullscreen (all signed-in members).
 * Tap = the NAS starts recording, tap again = stop (it also stops by itself, see cctv_record.py).
 * The state comes from the server, so every device shows the same recordings.
 * Saved recordings are in 🎞 Clips under "Manual". */
(function (root) {
  'use strict';

  function timeText(secs) {
    const s = Math.max(0, Math.floor(secs));
    return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;
  }

  /** What one camera shows. state: last server answer + `at` (ms); pending: 'start' | 'stop' | ''. */
  function viewOf(cam, state, pending, now) {
    if (pending) return { mode: 'busy', text: pending === 'start' ? 'Starting…' : 'Saving…', stale: false };
    const rec = state.cams[cam];
    if (!rec) return { mode: 'idle', text: '', stale: false };
    const secs = Math.min(rec.elapsed + (now - state.at) / 1000, state.cap);
    return { mode: 'rec', text: timeText(secs) + (state.ok ? '' : ' ?'), stale: !state.ok };
  }

  /** Recordings that ran in `prev` and are finished in `next`. */
  function endedOf(prev, next) {
    return Object.keys(prev.cams)
      .filter((cam) => !next.cams[cam] && next.last[cam])
      .map((cam) => ({ cam, ok: next.last[cam].ok, file: next.last[cam].file }));
  }

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = { timeText, viewOf, endedOf };
    return;
  }

  /* ---------- browser only ---------- */
  const POLL_MS = 10000;
  const NOTE_MS = 10000;
  let state = { ok: true, cap: 600, at: Date.now(), cams: {}, last: {} };
  let answers = 0; // a poll answer older than the newest tap is thrown away
  const pending = {};
  const notes = {}; // cam -> {text, file, error, timer}

  const cards = () => Array.from(document.querySelectorAll('#dynamic-cctv-grid > .cctv-card[data-cam-id]'));
  const isOpen = () => {
    const tab = document.getElementById('cctv-tab');
    return !!tab && !tab.classList.contains('hidden') && !document.hidden;
  };

  function note(cam, text, extra) {
    if (notes[cam]) clearTimeout(notes[cam].timer);
    notes[cam] = Object.assign({ text, timer: setTimeout(() => { delete notes[cam]; paint(); }, NOTE_MS) }, extra);
  }

  const noteEnd = (e) => (e.ok ? note(e.cam, 'Saved', { file: e.file }) : note(e.cam, 'Nothing was saved', { error: true }));

  function accept(data) {
    const next = { ok: data.ok, cap: data.cap, cams: data.cams || {}, last: data.last || {}, at: Date.now() };
    const ended = endedOf(state, next);
    state = next;
    ended.forEach(noteEnd);
    paint();
  }

  async function poll() {
    const asked = answers;
    try {
      const r = await fetch('/api/cctv_record/status', { credentials: 'same-origin', cache: 'no-store' });
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      const data = await r.json();
      if (asked === answers && !Object.keys(pending).length) accept(data);
    } catch (e) {
      state.ok = false; // keep the timers, but show that nobody confirms them
      paint();
    }
  }

  async function tap(cam) {
    if (pending[cam]) return;
    const action = state.cams[cam] ? 'stop' : 'start';
    pending[cam] = action;
    if (notes[cam]) { clearTimeout(notes[cam].timer); delete notes[cam]; }
    paint();
    let data = null;
    let message = 'No connection to the panel';
    try {
      const r = await fetch(`/api/cctv_record/${encodeURIComponent(cam)}/${action}`, { method: 'POST', credentials: 'same-origin' });
      const body = await r.json().catch(() => ({}));
      if (r.ok) data = body; else message = body.message || `Error ${r.status}`;
    } catch (e) { /* message above */ }
    delete pending[cam];
    answers += 1;
    if (data) { accept(data); return; }
    note(cam, message, { error: true });
    paint();
    poll();
  }

  function build(card) {
    const cam = card.dataset.camId;
    const box = document.createElement('div');
    box.className = 'cam-rec';
    box.innerHTML = '<span class="cam-rec__info" role="status"></span>' +
      '<button type="button" class="cam-rec__btn"><span class="cam-rec__icon"></span></button>';
    box.querySelector('button').addEventListener('click', (e) => { e.stopPropagation(); tap(cam); });
    card.appendChild(box);
    return box;
  }

  function paintInfo(info, view, n) {
    const key = JSON.stringify([view.mode, n && [n.text, n.file]]);
    if (info.dataset.key !== key) { // rebuilt only on a change, so screen readers do not read every second
      info.dataset.key = key;
      info.replaceChildren();
      if (view.mode === 'rec') {
        const time = document.createElement('span');
        time.setAttribute('aria-hidden', 'true');
        const word = document.createElement('span');
        word.className = 'sr-only';
        word.textContent = 'Recording';
        time.className = 'cam-rec__time';
        info.append(word, time);
        if (n && n.error) { // stop did not work: say so under the running timer
          const err = document.createElement('span');
          err.className = 'cam-rec__err';
          err.textContent = n.text;
          info.append(err);
        }
      } else if (n && n.file) {
        const [day, name] = n.file.split('/');
        const link = document.createElement('button');
        link.type = 'button';
        link.className = 'cam-rec__view';
        link.textContent = 'Saved · View';
        link.addEventListener('click', (e) => { e.stopPropagation(); window.openCctvClips({ day, name }); });
        info.append(link);
      } else {
        info.textContent = view.text || (n ? n.text : '');
      }
    }
    if (view.mode === 'rec') info.querySelector('.cam-rec__time').textContent = view.text;
    info.dataset.kind = view.mode === 'rec' ? (view.stale ? 'stale' : 'rec') : (view.mode === 'idle' && n && n.error ? 'error' : '');
    info.title = view.stale ? 'The NAS did not answer, so this is not confirmed' : '';
  }

  function paint() {
    const now = Date.now();
    cards().forEach((card) => {
      const cam = card.dataset.camId;
      const box = card.querySelector(':scope > .cam-rec') || build(card);
      const view = viewOf(cam, state, pending[cam], now);
      const btn = box.querySelector('.cam-rec__btn');
      const label = card.querySelector('.cctv-cam-label');
      const name = label ? label.textContent.trim() : cam;
      box.dataset.mode = view.mode;
      btn.disabled = view.mode === 'busy';
      btn.setAttribute('aria-label', `${view.mode === 'rec' ? 'Stop recording' : 'Record'} ${name}`);
      btn.title = view.mode === 'rec' ? 'Stop recording' : 'Record';
      paintInfo(box.querySelector('.cam-rec__info'), view, notes[cam]);
    });
  }

  function init() {
    const grid = document.getElementById('dynamic-cctv-grid');
    const tab = document.getElementById('cctv-tab');
    if (!grid || !tab) return;
    new MutationObserver(paint).observe(grid, { childList: true });
    let wasOpen = false;
    const opened = () => { const open = isOpen(); if (open && !wasOpen) poll(); wasOpen = open; };
    new MutationObserver(opened).observe(tab, { attributes: true, attributeFilter: ['class'] });
    document.addEventListener('visibilitychange', opened);
    setInterval(() => { if (isOpen()) poll(); }, POLL_MS);
    setInterval(() => { if (Object.keys(state.cams).length && isOpen()) paint(); }, 1000);
    paint();
    opened();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})(typeof window !== 'undefined' ? window : globalThis);
