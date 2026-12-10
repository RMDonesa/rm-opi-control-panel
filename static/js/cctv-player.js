/* CCTV tile player (loaded after scripts.js, replaces its attachCctvHls).
 * Real load stages (the old fake timer parked at 90%); per-tile watchdog that rebuilds only a
 * stuck tile, with capped retries + backoff, then an error state with a Retry button.
 * Leaving the tab / hiding the page pauses downloads but keeps the grid. After the dashboard
 * loads, playlists are pinged so the NAS HLS muxers are warm (a few KB, no video). */
(function () {
  'use strict';
  const STALL_MS = 12000;          // no progress this long -> rebuild this tile only
  const MAX_RETRIES = 4;
  const BACKOFF_MS = [1500, 3000, 6000, 10000];
  const RESUME_FRESH_MS = 20000;   // paused longer than this -> reattach at the live edge
  const WARM_EVERY_MS = 45000;     // NAS muxers close after ~60 s without requests
  const WARM_IDLE_LIMIT_MS = 10 * 60 * 1000;
  const FALLBACK_BASES = ['cam_49', 'cam_54', 'cam_79', 'cam_91']; // same as loadAutomatedCctvGrid
  const tiles = new Set();
  let watchdog = null;
  const now = () => Date.now(), cctvOpen = () => { const t = document.getElementById('cctv-tab'); return !!t && !t.classList.contains('hidden'); };
  const useNative = (v) => !!v.canPlayType('application/vnd.apple.mpegurl');

  function buildOverlay(card) {
    let el = card.querySelector('.cctv-loading-watermark');
    if (el) el.remove();
    el = document.createElement('div');
    el.className = 'cctv-loading-watermark absolute top-0 left-0 right-0 h-[calc(100%-3rem)] z-10 flex items-center justify-center pointer-events-none select-none transition-opacity duration-300 bg-black/40';
    el.innerHTML = '<div class="px-3 py-1.5 rounded-lg bg-gray-900/80 border border-teal-500/30 flex flex-col items-center gap-1 shadow-lg">' +
      '<div class="cctv-load-text text-[11px] font-mono font-bold tracking-wider text-teal-300"><span class="cctv-load-label">CONNECTING</span> <span class="cctv-load-pct text-white">0%</span></div>' +
      '<div class="cctv-load-track w-32 h-1 bg-gray-800 rounded-full overflow-hidden"><div class="cctv-load-bar h-full bg-teal-400 transition-all duration-300" style="width:0%"></div></div>' +
      '<button type="button" style="pointer-events:auto" class="cctv-retry-btn hidden mt-1 px-3 py-1 rounded bg-amber-600 hover:bg-amber-500 text-white text-[11px] font-bold uppercase tracking-wider">Retry</button></div>';
    card.appendChild(el);
    return el;
  }

  function show(t, label, pct, failed) {
    const ui = t.ui; if (!ui) return;
    ui.querySelector('.cctv-load-label').textContent = label;
    const pctEl = ui.querySelector('.cctv-load-pct');
    pctEl.textContent = failed || pct == null ? '' : Math.round(pct) + '%';
    if (pct != null) ui.querySelector('.cctv-load-bar').style.width = Math.round(pct) + '%';
    ui.querySelector('.cctv-load-track').classList.toggle('hidden', !!failed);
    ui.querySelector('.cctv-retry-btn').classList.toggle('hidden', !failed);
    ui.querySelector('.cctv-load-text').style.color = failed ? '#fca5a5' : '';
    // Above the card's click overlay (z-20) only when the Retry button must be clickable.
    ui.style.zIndex = failed ? '35' : ''; // prebuilt Tailwind has no z-30 class
    ui.classList.remove('hidden');
    ui.style.opacity = '1';
  }

  function hide(t) {
    if (!t.ui) return;
    t.ui.style.opacity = '0';
    setTimeout(() => { if (t.live) t.ui.classList.add('hidden'); }, 300);
  }

  function progress(t, label, pct) {
    t.lastProgress = now();
    if (!t.live && label) show(t, t.retries ? label + ' · RETRY ' + t.retries : label, pct);
  }

  function teardown(t) {
    clearTimeout(t.retryTimer);
    t.retryTimer = null;
    t.live = false;
    if (t.hls) { try { t.hls.destroy(); } catch (e) {} t.hls = null; }
    t.video._hls = null;
    try { t.video.pause(); t.video.removeAttribute('src'); t.video.load(); } catch (e) {}
  }

  function start(t) {
    if (!t.video.isConnected) { teardown(t); tiles.delete(t); return; }
    teardown(t);
    t.failed = false;
    t.paused = false;
    t.mediaRecovered = false;
    t.lastTime = -1;
    progress(t, 'CONNECTING', 10);
    const v = t.video;
    if (useNative(v)) {
      v.src = t.url;
    } else if (window.Hls && Hls.isSupported()) {
      const hls = new Hls({
        lowLatencyMode: true,
        enableWorker: true,
        liveSyncDurationCount: 2,
        liveMaxLatencyDurationCount: 5,
        maxLiveSyncPlaybackRate: 1.15,
        maxBufferLength: 6,
        maxMaxBufferLength: 10,
        backBufferLength: 8,
        xhrSetup: (xhr) => { xhr.withCredentials = true; }
      });
      hls.on(Hls.Events.MANIFEST_PARSED, () => { progress(t, 'BUFFERING', 40); v.play().catch(() => {}); });
      hls.on(Hls.Events.LEVEL_LOADED, () => progress(t, 'BUFFERING', 55));
      hls.on(Hls.Events.FRAG_LOADED, () => progress(t, 'BUFFERING', 80));
      hls.on(Hls.Events.ERROR, (ev, data) => {
        if (!data.fatal || t.hls !== hls) return;
        if (data.type === Hls.ErrorTypes.MEDIA_ERROR && !t.mediaRecovered) {
          t.mediaRecovered = true;
          try { hls.recoverMediaError(); return; } catch (e) {}
        }
        retry(t, data.details || data.type);
      });
      hls.loadSource(t.url);
      hls.attachMedia(v);
      t.hls = hls;
      v._hls = hls; // scripts.js destroys v._hls when it rebuilds or clears the grid
    } else {
      show(t, 'HLS NOT SUPPORTED', null, true);
      t.failed = true;
      return;
    }
    v.play().catch(() => {});
  }

  function retry(t, reason) {
    if (t.paused || t.failed || t.retryTimer) return;
    console.warn('[CCTV] ' + t.url + ' -> rebuild (' + reason + ')');
    teardown(t);
    if (t.retries >= MAX_RETRIES) {
      t.failed = true;
      show(t, 'STREAM UNAVAILABLE', null, true);
      return;
    }
    t.retries += 1;
    show(t, 'RETRYING (' + t.retries + '/' + MAX_RETRIES + ')', 5);
    t.retryTimer = setTimeout(() => { t.retryTimer = null; if (!t.paused) start(t); }, BACKOFF_MS[t.retries - 1]);
  }

  function bindVideo(t) {
    const v = t.video;
    v.addEventListener('loadedmetadata', () => progress(t, 'BUFFERING', 50));
    v.addEventListener('progress', () => { if (!t.live) progress(t, 'BUFFERING', 80); });
    v.addEventListener('timeupdate', () => {
      if (v.readyState < 2 || v.paused || v.currentTime === t.lastTime) return;
      t.lastTime = v.currentTime;
      t.lastProgress = now();
      if (!t.live) { t.live = true; t.retries = 0; show(t, 'LIVE', 100); hide(t); }
    });
    v.addEventListener('error', () => { if (v.getAttribute('src') && !t.hls) retry(t, 'video error'); });
    t.ui.querySelector('.cctv-retry-btn').addEventListener('click', (e) => {
      e.stopPropagation();
      t.retries = 0;
      start(t);
    });
  }

  function tick() {
    const ts = now();
    tiles.forEach((t) => {
      if (!t.video.isConnected) { teardown(t); tiles.delete(t); return; }
      if (t.paused || t.failed || t.retryTimer) return;
      if (ts - t.lastProgress > STALL_MS) retry(t, t.live ? 'playback stalled' : 'no progress');
    });
    if (!tiles.size) { clearInterval(watchdog); watchdog = null; }
  }

  window.attachCctvHls = function (video) {
    if (!video) return;
    const url = video.getAttribute('data-hls-src');
    if (!url) return;
    if (video._cctv) { teardown(video._cctv); tiles.delete(video._cctv); }
    const card = video.closest('.cctv-card') || video.parentElement;
    const t = { video, url, ui: buildOverlay(card), hls: null, retries: 0, live: false, paused: false,
      failed: false, retryTimer: null, lastProgress: now(), pausedAt: 0, lastTime: -1 };
    video._cctv = t;
    tiles.add(t);
    bindVideo(t);
    start(t);
    if (!watchdog) watchdog = setInterval(tick, 2000);
  };

  function pauseTile(t) {
    if (t.paused) return;
    t.paused = true;
    t.pausedAt = now();
    t.needsFresh = !!t.retryTimer || !t.live;
    clearTimeout(t.retryTimer);
    t.retryTimer = null;
    if (t.hls) { try { t.hls.stopLoad(); } catch (e) {} }
    try { t.video.pause(); } catch (e) {}
  }

  function pauseAll() {
    tiles.forEach(pauseTile);
  }

  function pauseExcept(activeVideo) {
    tiles.forEach((t) => { if (t.video !== activeVideo) pauseTile(t); });
  }

  function resumeAll() {
    tiles.forEach((t) => {
      if (!t.paused) return;
      // Native HLS would resume from the old position, so it always reattaches at the live edge.
      if (t.failed || t.needsFresh || !t.hls || now() - t.pausedAt > RESUME_FRESH_MS) { t.retries = 0; start(t); return; }
      t.paused = false;
      t.lastProgress = now();
      if (t.hls) { try { t.hls.startLoad(-1); } catch (e) {} }
      t.video.play().catch(() => {});
    });
  }

  // Reuse the paused grid when it is still in the selected quality; false = caller must build it.
  function resumeGrid() {
    const toggle = document.getElementById('cctv-quality-toggle');
    const mode = toggle && toggle.checked ? 'high' : 'low';
    const live = Array.from(tiles).filter((t) => t.video.isConnected);
    if (!live.length || live.some((t) => t.url.indexOf('_' + mode + '/') === -1)) return false;
    resumeAll();
    return true;
  }

  document.addEventListener('visibilitychange', () => {
    if (document.hidden) pauseAll();
    else if (cctvOpen()) resumeAll();
    else scheduleWarm(0);
  });

  // ---- Background warm-up (server side only; see header comment) ----
  let lastInput = now(), lastWarm = 0, warmTimer = null, warmOn = false;
  ['pointerdown', 'keydown'].forEach((ev) => document.addEventListener(ev, () => {
    lastInput = now();
    if (warmOn && !warmTimer) scheduleWarm(0); // restart after an idle stop
  }, { passive: true }));
  function warmAllowed() {
    const c = navigator.connection;
    if (c && (c.saveData || /(^|-)2g$/.test(c.effectiveType || ''))) return false;
    return localStorage.getItem('loggedIn') === 'true';
  }

  function warm() {
    if (document.hidden || cctvOpen() || !warmAllowed() || now() - lastInput > WARM_IDLE_LIMIT_MS) { warmTimer = null; return; }
    if (now() - lastWarm < 10000) { scheduleWarm(WARM_EVERY_MS); return; } // several triggers at once
    lastWarm = now();
    const toggle = document.getElementById('cctv-quality-toggle');
    const mode = toggle && toggle.checked ? 'high' : 'low';
    const bases = (window.discoveredCctvBases && window.discoveredCctvBases.length) ? window.discoveredCctvBases : FALLBACK_BASES;
    bases.forEach((b) => { // abort after 5 s: a hung camera must not hold one of the browser's 6 connections
      const ac = window.AbortController ? new AbortController() : null;
      if (ac) setTimeout(() => ac.abort(), 5000);
      fetch('/cctv/' + b + '_' + mode + '/index.m3u8', { credentials: 'include', cache: 'no-store', signal: ac && ac.signal }).catch(() => {});
    });
    scheduleWarm(WARM_EVERY_MS);
  }

  function scheduleWarm(delay) {
    if (!warmOn) return;
    clearTimeout(warmTimer);
    warmTimer = setTimeout(() => (window.requestIdleCallback ? requestIdleCallback(warm, { timeout: 3000 }) : warm()), delay);
  }

  // Background pre-warming is disabled on non-CCTV tabs to keep idle Home
  // traffic and NAS go2rtc load at zero; warm-up only runs once CCTV is opened.
  if (typeof window.attachCctvHls === 'function') {
    const _origAttach = window.attachCctvHls;
    window.attachCctvHls = function () {
      warmOn = true;
      return _origAttach.apply(this, arguments);
    };
  }

  window.cctvPlayer = { pauseAll, pauseExcept, resumeAll, resumeGrid, STALL_MS, MAX_RETRIES };
})();
