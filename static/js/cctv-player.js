/* CCTV tile player (loaded after scripts.js, replaces attachCctvHls).
 * - iPhone Safari (!window.MediaSource): synchronous native HLS for hardware playback
 *   with zero hls.js download and preserved tap-gesture autoplay.
 * - Android Chrome & Desktop: local hls.js with liveSyncDuration: 2.5 s (pulls already-hot
 *   MediaMTX segments in one round-trip for ~1.5 s first frame even over Cloudflare).
 * - Per-tile stall watchdog with capped retries + backoff; pauses streams when tab hides. */
(function () {
  'use strict';
  const STALL_MS = 12000;          // no progress this long -> rebuild this tile only
  const MAX_RETRIES = 4;
  const BACKOFF_MS = [1200, 2500, 5000, 9000];
  const RESUME_FRESH_MS = 20000;   // paused longer than this -> reattach at the live edge
  const tiles = new Set();
  let watchdog = null;
  let gestureUnlockBound = false;
  const now = () => Date.now();
  const cctvOpen = () => {
    const t = document.getElementById('cctv-tab');
    return !!t && !t.classList.contains('hidden');
  };
  const useNative = (v) => !!v.canPlayType('application/vnd.apple.mpegurl');

  function prepVideo(v) {
    v.muted = true;
    v.defaultMuted = true;
    v.playsInline = true;
    v.autoplay = true;
    v.setAttribute('muted', '');
    v.setAttribute('playsinline', '');
    v.setAttribute('webkit-playsinline', '');
  }

  function armGestureUnlock() {
    if (gestureUnlockBound) return;
    gestureUnlockBound = true;
    const unlock = () => {
      gestureUnlockBound = false;
      tiles.forEach((tile) => {
        if (tile.paused || tile.live || !tile.video.isConnected) return;
        tile.needsTap = false;
        tile.lastProgress = now();
        prepVideo(tile.video);
        tile.video.play().catch(() => {});
      });
    };
    document.addEventListener('touchstart', unlock, { once: true, passive: true });
    document.addEventListener('pointerdown', unlock, { once: true, passive: true });
  }

  // Request playback; when iOS blocks autoplay (Low Power Mode, in-app browsers such as
  // Telegram's), show TAP TO PLAY instead of a stuck CONNECTING bar.
  function kickPlay(t) {
    const p = t.video.play();
    if (!p || typeof p.catch !== 'function') return;
    p.catch((err) => {
      if (!err || err.name !== 'NotAllowedError' || t.paused || t.live) return;
      t.needsTap = true;
      armGestureUnlock();
      show(t, 'TAP TO PLAY', t.lastPct || 10);
      if (window.cctvPreview) window.cctvPreview.start(t);
    });
  }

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
    ui.style.zIndex = failed ? '35' : '';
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
    if (!t.live && label) {
      const nextPct = pct == null ? null : Math.max(t.lastPct || 0, pct);
      if (nextPct != null) t.lastPct = nextPct;
      show(t, t.retries ? label + ' · RETRY ' + t.retries : label, nextPct);
    }
  }

  function stopPreview(t) { if (window.cctvPreview) window.cctvPreview.stop(t); }

  function teardown(t) {
    stopPreview(t);
    t.gen = (t.gen || 0) + 1;
    clearTimeout(t.retryTimer);
    t.retryTimer = null;
    t.live = false;
    t.mode = '';
    t.lastPct = 0;
    if (t.hls) { try { t.hls.destroy(); } catch (e) {} t.hls = null; }
    t.video._hls = null;
    try {
      const hasSource = !!t.video.getAttribute('src') || !!t.video.srcObject || !!t.video.querySelector('source');
      if (hasSource) {
        t.video.pause();
        t.video.srcObject = null;
        t.video.removeAttribute('src');
        t.video.querySelectorAll('source').forEach((s) => s.remove());
        t.video.load();
      }
    } catch (e) {}
  }

  function start(t, adoptPrebound) {
    if (!t.video.isConnected) { teardown(t); tiles.delete(t); return; }
    const v = t.video;
    if (adoptPrebound && v.dataset && v.dataset.nativePrebound === '1') {
      delete v.dataset.nativePrebound;
      t.failed = false;
      t.paused = false;
      t.mediaRecovered = false;
      t.lastTime = -1;
      t.mode = 'native-hls';
      prepVideo(v);
      progress(t, 'CONNECTING', 10);
      // iOS Safari does not fetch media until playback is requested, so waiting for
      // loadedmetadata deadlocks at 10% on a direct #cctv-tab load. Ask to play now
      // (muted inline play needs no tap); if iOS still refuses, say so instead of hanging.
      kickPlay(t);
      return;
    }

    teardown(t);
    t.failed = false;
    t.paused = false;
    t.mediaRecovered = false;
    t.lastTime = -1;
    const gen = t.gen;
    prepVideo(v);
    progress(t, 'CONNECTING', 10);

    // 1. iPhone Safari (!window.MediaSource): attach native <source> + load() and play on metadata.
    if (!window.MediaSource && useNative(v)) {
      t.mode = 'native-hls';
      const srcEl = document.createElement('source');
      srcEl.src = t.url;
      srcEl.type = 'application/vnd.apple.mpegurl';
      v.appendChild(srcEl);
      v.load();
      kickPlay(t);
      return;
    }

    // 2. Android Chrome & Desktop: local hls.js tuned for ~1.5 s startup across all cameras.
    const attachHls = () => {
      if (t.gen !== gen || t.paused || !v.isConnected) return;
      if (window.Hls && Hls.isSupported()) {
        t.mode = 'hls';
        const hls = new Hls({
          lowLatencyMode: false,
          enableWorker: true,
          // ~2.5 s behind live (1 s keyframes on the NAS); if a stall leaves us
          // >7 s behind, jump to live; smaller drift is caught up at 1.5x speed.
          liveSyncDuration: 2.5,
          liveMaxLatencyDuration: 7,
          maxLiveSyncPlaybackRate: 1.5,
          maxBufferLength: 6,
          maxMaxBufferLength: 10,
          backBufferLength: 6,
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
        v._hls = hls;
        v.play().catch(() => {});
      } else if (useNative(v)) {
        t.mode = 'native-hls';
        v.src = t.url;
        v.play().catch(() => {});
      } else {
        show(t, 'HLS NOT SUPPORTED', null, true);
        t.failed = true;
      }
    };

    if (!window.Hls && typeof window.ensureHlsJs === 'function') {
      window.ensureHlsJs().catch(() => {}).then(attachHls);
    } else {
      attachHls();
    }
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
    v.addEventListener('loadedmetadata', () => {
      progress(t, 'BUFFERING', 50);
      if (v.paused && !t.paused) {
        kickPlay(t);
      }
    });
    v.addEventListener('progress', () => { if (!t.live) progress(t, 'BUFFERING', 80); });
    v.addEventListener('canplay', () => {
      if (v.paused && !t.paused) {
        kickPlay(t);
      }
    });
    v.addEventListener('timeupdate', () => {
      if (v.readyState < 2 || v.paused || v.currentTime === t.lastTime) return;
      t.lastTime = v.currentTime;
      t.lastProgress = now();
      if (!t.live) { t.live = true; t.retries = 0; stopPreview(t); show(t, 'LIVE', 100); hide(t); }
    });
    v.addEventListener('error', () => {
      if (t.mode === 'native-hls' && (v.getAttribute('src') || v.querySelector('source'))) retry(t, 'video error');
    });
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
      if (t.paused || t.failed || t.retryTimer || t.needsTap) return;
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
    const t = {
      video, url, ui: buildOverlay(card), hls: null, mode: '', gen: 0,
      retries: 0, live: false, paused: false, failed: false, retryTimer: null,
      lastProgress: now(), pausedAt: 0, lastTime: -1, lastPct: 0
    };
    video._cctv = t;
    tiles.add(t);
    bindVideo(t);
    start(t, true);
    if (!watchdog) watchdog = setInterval(tick, 2000);
  };

  function destroyTile(video) {
    if (!video || !video._cctv) return;
    teardown(video._cctv);
    tiles.delete(video._cctv);
    video._cctv = null;
  }

  function pauseTile(t) {
    if (t.paused) return;
    t.paused = true;
    stopPreview(t);
    t.pausedAt = now();
    t.needsFresh = !!t.retryTimer || !t.live;
    clearTimeout(t.retryTimer);
    t.retryTimer = null;
    if (t.hls) { try { t.hls.stopLoad(); } catch (e) {} }
    try { t.video.pause(); } catch (e) {}
  }

  function pauseAll() { tiles.forEach(pauseTile); }

  function pauseExcept(activeVideo) {
    tiles.forEach((t) => { if (t.video !== activeVideo) pauseTile(t); });
  }

  function resumeAll() {
    tiles.forEach((t) => {
      if (!t.paused) return;
      if (t.failed || t.needsFresh || !t.hls || now() - t.pausedAt > RESUME_FRESH_MS) {
        t.retries = 0;
        start(t);
        return;
      }
      t.paused = false;
      t.lastProgress = now();
      if (t.hls) { try { t.hls.startLoad(-1); } catch (e) {} }
      t.video.play().catch(() => {});
    });
  }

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
  });

  window.cctvPlayer = { pauseAll, pauseExcept, resumeAll, resumeGrid, destroyTile, STALL_MS, MAX_RETRIES };
})();
