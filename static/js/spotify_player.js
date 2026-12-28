/* Spotify player on Home: now playing, transport buttons, volume slider.
   Server: GET /api/spotify/now, POST /api/spotify/control (see spotify_controls.py). */
(function () {
  const $ = (id) => document.getElementById(id);
  const POLL_MS = 15000;
  const LABEL = { toggle: 'Play/pause', stop: 'Stop', previous: 'Previous',
                  next: 'Next', shuffle: 'Shuffle', vol_up: 'Volume up', vol_down: 'Volume down', volume: 'Volume' };
  const KEEP_OPEN_MS = 5 * 60 * 1000;   // stay open this long after a tap, even when paused
  let dragging = false, volSetAt = 0, shuffleSetAt = 0, touchedAt = 0, last = null, cmdsLoaded = false;

  const recent = () => Date.now() - touchedAt < KEEP_OPEN_MS;

  function setOpen(on) {
    const p = $('sp-player');
    if (!p) return;
    p.dataset.open = on ? 'true' : 'false';
    p.inert = !on;
  }

  const status = (t, k) => window.spSetStatus && window.spSetStatus(t, k);

  function showPlaying(on) {
    const t = $('sp-toggle');
    if (!t) return;
    t.dataset.state = on ? 'playing' : 'paused';
    t.setAttribute('aria-label', on ? 'Pause' : 'Play');
  }

  function showShuffle(on, smart, force) {
    const b = $('sp-shuffle');
    if (!b) return;
    if (!force && Date.now() - shuffleSetAt < 4000) return;
    const mode = smart ? 'smart' : (on ? 'on' : 'off');
    const label = smart ? 'Smart Shuffle active (tap to turn off)'
                        : (on ? 'Shuffle on' : 'Shuffle off');
    b.dataset.shuffle = mode;
    b.setAttribute('aria-pressed', (on || smart) ? 'true' : 'false');
    b.setAttribute('aria-label', label);
    b.title = smart ? 'Smart Shuffle active (tap to turn off)' : (on ? 'Shuffle: On' : 'Shuffle: Off');
  }

  function showVolume(v, force) {
    const r = $('sp-vol-range');
    if (v == null || !r) return;
    // Spotify reports the old level for a moment after a change: don't jump back.
    if (!force && (dragging || Date.now() - volSetAt < 4000)) return;
    r.value = v;
    r.style.setProperty('--pct', `${v}%`);
    $('sp-vol').textContent = v;
  }

  function showNow(d, state) {
    const box = $('sp-now'), art = $('sp-art');
    if (!box) return;
    box.dataset.state = state;
    if (state === 'stale') { $('sp-sub').textContent = 'Not updating. Check your connection.'; return; }
    if (state === 'error') { $('sp-title').textContent = "Can't read Spotify";
                             $('sp-sub').textContent = d.error || ''; art.hidden = true;
                             setOpen(recent()); return; }
    const idle = d.idle || !d.title;
    $('sp-player').dataset.source = d.source || 'spotify';  // YouTube has no shuffle/previous/next
    setOpen(!idle && (d.playing || recent()));
    $('sp-title').textContent = idle ? 'Nothing playing' : d.title;
    const sub = $('sp-sub');
    sub.textContent = idle ? 'Search above to start something on the Hub.' : '';
    if (!idle) {
      [[d.artist, ''], [d.device && `on ${d.device}`, 'sp__dev']].forEach(([txt, cls]) => {
        if (!txt) return;
        const el = document.createElement('span');
        el.className = cls; el.textContent = txt; sub.append(el);
      });
    }
    if (!idle && d.art) { if (art.src !== d.art) art.src = d.art; art.hidden = false; }
    else art.hidden = true;
    showPlaying(!idle && d.playing);
    showShuffle(!idle && !!d.shuffle, !idle && !!d.smart_shuffle);
    $('sp-vol-range').disabled = idle || d.can_volume === false;
    if (!idle) showVolume(d.volume);
  }

  async function refresh(delay) {
    if (delay) { setTimeout(() => refresh(0), delay); return; }
    try {
      const r = await fetch('/api/spotify/now', { signal: AbortSignal.timeout(10000) });
      const d = await r.json();
      if (!(r.ok && d.ok)) { showNow(d, 'error'); return; }
      if (!cmdsLoaded && window.loadSpotifyCommands) { cmdsLoaded = true; window.loadSpotifyCommands(); }
      last = d;
      showNow(d, d.idle ? 'idle' : 'ok');
    } catch (e) {
      if (last) showNow(last, 'stale'); else showNow({ error: 'Dashboard unreachable.' }, 'error');
    }
  }

  async function control(action, btn, value) {
    touchedAt = Date.now();
    if (btn) btn.disabled = true;
    status(`${LABEL[action] || action}…`, 'busy');
    try {
      const r = await fetch('/api/spotify/control', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ action, value }), signal: AbortSignal.timeout(15000),
      });
      let d = {};
      try { d = await r.json(); } catch (e) { /* non-JSON reply */ }
      if (!(r.ok && d.ok)) { status(d.error || `Dashboard error (${r.status}).`, 'error'); return; }
      if (action.startsWith('vol')) { volSetAt = Date.now(); showVolume(d.volume, true);
                                      status(`Volume ${d.volume}%`, 'ok'); return; }
      if (action === 'shuffle') { shuffleSetAt = Date.now(); showShuffle(!!d.shuffle, !!d.smart_shuffle, true);
                                  status(d.shuffle ? 'Shuffle on' : 'Shuffle off', 'ok'); refresh(800); return; }
      if (d.state) showPlaying(d.state === 'playing');
      status({ paused: 'Paused', stopped: 'Stopped', playing: 'Playing' }[d.state] || 'Done', 'ok');
      refresh(800);  // pick up the new track / state
    } catch (e) {
      status(e.name === 'TimeoutError' ? 'No reply from the dashboard. Try again.'
                                       : 'Dashboard unreachable. Check your connection.', 'error');
    } finally {
      if (btn) btn.disabled = false;
    }
  }

  const onHome = () => { const t = $('member-panel-tab'); return t && !t.classList.contains('hidden'); };

  function tick() { if (!document.hidden && onHome()) refresh(0); }

  // Called by the search box right after Play works: open now, fill in details shortly.
  function wake(title, opts) {
    touchedAt = Date.now();
    if (title) { $('sp-title').textContent = title; $('sp-sub').textContent = 'Starting on the Hub…'; $('sp-art').hidden = true; }
    $('sp-now').dataset.state = 'ok';
    $('sp-player').dataset.source = (opts && opts.source) || 'spotify';
    showPlaying(true);
    if (opts && opts.shuffle) { shuffleSetAt = Date.now(); showShuffle(true, !!opts.smart_shuffle, true); }
    setOpen(true);
    refresh(1500);
  }

  window.spPlayer = { refresh, wake };

  document.addEventListener('DOMContentLoaded', () => {
    if (!$('sp-now')) return;
    document.querySelectorAll('[data-sp]').forEach((b) =>
      b.addEventListener('click', () => control(b.dataset.sp, b)));
    const range = $('sp-vol-range');
    range.addEventListener('input', () => {
      dragging = true; touchedAt = Date.now();
      range.style.setProperty('--pct', `${range.value}%`);
      $('sp-vol').textContent = range.value;
    });
    range.addEventListener('change', () => { dragging = false; control('volume', null, +range.value); });
    refresh(window.location.hash === '#cctv-tab' ? 6000 : 0);
    setInterval(tick, POLL_MS);
    document.addEventListener('visibilitychange', tick);
  });
})();
