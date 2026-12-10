/* CCTV tile player (loaded after scripts.js & cctv-mse.js, replaces attachCctvHls).
 * Primary transport: go2rtc WebSocket MSE (/cctv-ws?src=<stream>) for sub-second startup
 * over both Wi-Fi and mobile data. Automatically falls back to tuned local hls.js
 * (preferring hls.js before native HLS so Android never hits slow native HLS), or native
 * HLS on iOS Safari without MSE. Leaving the tab / hiding the page closes streams cleanly. */
(function () {
  'use strict';
  const STALL_MS = 12000;          // no progress this long -> rebuild this tile only
  const MSE_FIRST_FRAME_MS = 9500; // allow WS handshake + ~2-3 s browser MSE preroll before falling back to HLS
  const MAX_RETRIES = 4;
  const BACKOFF_MS = [1200, 2500, 5000, 9000];
  const RESUME_FRESH_MS = 20000;   // paused longer than this -> reattach at the live edge
  const tiles = new Set();
  let watchdog = null;
  const now = () => Date.now();
  const cctvOpen = () => {
    const t = document.getElementById('cctv-tab');
    return !!t && !t.classList.contains('hidden');
  };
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

  function prepVideo(v) {
    // iOS Safari does NOT reliably sync the `muted` HTML attribute from innerHTML to the
    // live JS property, causing autoplay to be blocked on direct #cctv-tab refreshes.
    v.muted = true;
    v.defaultMuted = true;
    v.playsInline = true;
    v.autoplay = true;
    v.preload = 'auto';
    v.setAttribute('muted', '');
    v.setAttribute('playsinline', '');
    v.setAttribute('webkit-playsinline', '');
  }

  function showTapToPlay(t) {
    if (!t.ui || t.live || t.paused) return;
    t.awaitingTap = true;
    const ui = t.ui;
    ui.querySelector('.cctv-load-label').textContent = 'TAP TO PLAY';
    ui.querySelector('.cctv-load-pct').textContent = '';
    ui.querySelector('.cctv-load-track').classList.add('hidden');
    const btn = ui.querySelector('.cctv-retry-btn');
    btn.textContent = 'Play';
    btn.classList.remove('hidden');
    ui.querySelector('.cctv-load-text').style.color = '#5eead4';
    ui.style.zIndex = '35';
    ui.classList.remove('hidden');
    ui.style.opacity = '1';
  }

  function show(t, label, pct, failed) {
    const ui = t.ui; if (!ui) return;
    t.awaitingTap = false;
    ui.querySelector('.cctv-load-label').textContent = label;
    const pctEl = ui.querySelector('.cctv-load-pct');
    pctEl.textContent = failed || pct == null ? '' : Math.round(pct) + '%';
    if (pct != null) ui.querySelector('.cctv-load-bar').style.width = Math.round(pct) + '%';
    ui.querySelector('.cctv-load-track').classList.toggle('hidden', !!failed);
    const btn = ui.querySelector('.cctv-retry-btn');
    btn.textContent = 'Retry';
    btn.classList.toggle('hidden', !failed);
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

  function teardown(t) {
    t.gen = (t.gen || 0) + 1;
    clearTimeout(t.retryTimer);
    t.retryTimer = null;
    clearTimeout(t.mseStartTimer);
    t.mseStartTimer = null;
    t.live = false;
    t.awaitingTap = false;
    t.mode = '';
    t.lastPct = 0;
    if (t.mse) { try { t.mse.destroy(); } catch (e) {} t.mse = null; }
    if (t.hls) { try { t.hls.destroy(); } catch (e) {} t.hls = null; }
    t.video._hls = null;
    try {
      const hadSource = !!t.video.getAttribute('src') || !!t.video.srcObject;
      if (hadSource) {
        t.video.pause();
        t.video.srcObject = null;
        t.video.removeAttribute('src');
        t.video.load();
      }
    } catch (e) {}
  }

  function startHls(t) {
    const gen = t.gen;
    const v = t.video;
    t.mode = 'hls';
    // On iPhone Safari (!window.MediaSource), native HLS is hardware-accelerated and avoids
    // ManagedMediaSource stalls that hls.js v1.6 triggers on multi-tile grids.
    if (!window.MediaSource && useNative(v)) {
      t.mode = 'native-hls';
      prepVideo(v);
      v.src = t.url;
      v.load();
      const p = v.play();
      if (p && typeof p.catch === 'function') {
        p.catch((err) => {
          if (err && err.name === 'NotAllowedError' && t.gen === gen && !t.paused && !t.live) {
            showTapToPlay(t);
          }
        });
      }
      return;
    }
    const attachNow = () => {
      if (t.gen !== gen || t.paused || !v.isConnected) return;
      // On Android/Desktop (window.MediaSource present), prefer hls.js BEFORE native HLS.
      if (window.Hls && Hls.isSupported()) {
        const hls = new Hls({
          lowLatencyMode: false,
          enableWorker: true,
          liveSyncDurationCount: 1,
          liveMaxLatencyDurationCount: 4,
          maxLiveSyncPlaybackRate: 1.2,
          maxBufferLength: 4,
          maxMaxBufferLength: 8,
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
        show(t, 'STREAM NOT SUPPORTED', null, true);
        t.failed = true;
      }
    };

    if (!window.Hls && typeof window.ensureHlsJs === 'function') {
      progress(t, 'LOADING PLAYER', 20);
      window.ensureHlsJs().catch(() => {}).then(attachNow);
    } else {
      attachNow();
    }
  }

  function start(t, forceHls) {
    if (!t.video.isConnected) { teardown(t); tiles.delete(t); return; }
    teardown(t);
    t.failed = false;
    t.paused = false;
    t.mediaRecovered = false;
    t.lastTime = -1;
    prepVideo(t.video);
    progress(t, 'CONNECTING', 10);

    const gen = t.gen;
    const streamName = window.cctvMse ? window.cctvMse.extractStreamName(t.url) : '';
    const tryMse = !forceHls && !t.preferHls && streamName && window.cctvMse && window.cctvMse.isSupported();
    if (tryMse) {
      t.mode = 'mse';
      t.mse = window.cctvMse.attach(t.video, streamName, {
        onProgress: (label, pct) => { if (t.gen === gen) progress(t, label, pct); },
        onFallback: (reason) => {
          if (t.gen !== gen || t.paused) return;
          console.info('[CCTV] ' + streamName + ' MSE fallback -> HLS (' + reason + ')');
          t.mse = null;
          t.preferHls = true;
          start(t, true);
        },
        onError: (reason) => {
          if (t.gen !== gen || t.paused) return;
          // After 2 MSE drops, switch this tile to HLS on retry.
          if (t.retries >= 1) t.preferHls = true;
          retry(t, 'mse:' + reason);
        }
      });
      if (t.mse) {
        t.mseStartTimer = setTimeout(() => {
          t.mseStartTimer = null;
          if (t.gen !== gen || t.paused || t.live) return;
          console.info('[CCTV] ' + streamName + ' MSE first-frame timeout -> HLS');
          t.preferHls = true;
          start(t, true);
        }, MSE_FIRST_FRAME_MS);
        return;
      }
    }

    startHls(t);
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
      if (v.paused && !t.paused) v.play().catch(() => {});
    });
    v.addEventListener('progress', () => { if (!t.live) progress(t, 'BUFFERING', 80); });
    v.addEventListener('canplay', () => { if (v.paused && !t.paused) v.play().catch(() => {}); });
    v.addEventListener('timeupdate', () => {
      if (v.readyState < 2 || v.paused || v.currentTime === t.lastTime) return;
      t.lastTime = v.currentTime;
      t.lastProgress = now();
      if (!t.live) {
        clearTimeout(t.mseStartTimer);
        t.mseStartTimer = null;
        t.awaitingTap = false;
        t.live = true; t.retries = 0; show(t, 'LIVE', 100); hide(t);
      }
    });
    v.addEventListener('error', () => {
      // Only treat <video> error events as fatal in native-hls mode (ignore stale teardown
      // errors fired asynchronously after clearing an MSE blob: URL or while hls.js loads).
      if (t.mode === 'native-hls' && v.getAttribute('src')) retry(t, 'video error');
    });
    t.ui.querySelector('.cctv-retry-btn').addEventListener('click', (e) => {
      e.stopPropagation();
      if (t.awaitingTap) {
        // User gesture unlocks all paused/blocked tiles at once (e.g., iOS Low Power Mode).
        tiles.forEach((tile) => {
          if (tile.paused || tile.live || !tile.video.isConnected) return;
          tile.awaitingTap = false;
          prepVideo(tile.video);
          tile.lastProgress = now();
          show(tile, 'BUFFERING', Math.max(tile.lastPct || 15, 25));
          tile.video.play().catch(() => start(tile));
        });
        return;
      }
      t.retries = 0;
      t.preferHls = false;
      if (window.cctvMse && window.cctvMse.resetCooldown) window.cctvMse.resetCooldown();
      start(t);
    });
  }

  function tick() {
    const ts = now();
    tiles.forEach((t) => {
      if (!t.video.isConnected) { teardown(t); tiles.delete(t); return; }
      if (t.paused || t.failed || t.retryTimer || t.awaitingTap) return;
      if (ts - t.lastProgress > STALL_MS) {
        if (t.mode === 'mse') t.preferHls = true;
        retry(t, t.live ? 'playback stalled' : 'no progress');
      }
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
      video, url, ui: buildOverlay(card), hls: null, mse: null, mode: '',
      preferHls: false, gen: 0, retries: 0, live: false, paused: false,
      failed: false, retryTimer: null, lastProgress: now(), pausedAt: 0, lastTime: -1
    };
    video._cctv = t;
    tiles.add(t);
    bindVideo(t);
    start(t);
    if (!watchdog) watchdog = setInterval(tick, 2000);
  };

  function destroyTile(video) {
    if (!video || !video._cctv) return;
    const t = video._cctv;
    teardown(t);
    tiles.delete(t);
    video._cctv = null;
  }

  function pauseTile(t) {
    if (t.paused) return;
    t.paused = true;
    t.pausedAt = now();
    t.needsFresh = !!t.retryTimer || !t.live || t.mode === 'mse';
    clearTimeout(t.retryTimer);
    t.retryTimer = null;
    if (t.mse) { try { t.mse.destroy(); } catch (e) {} t.mse = null; }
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
  });

  window.cctvPlayer = { pauseAll, pauseExcept, resumeAll, resumeGrid, destroyTile, STALL_MS, MAX_RETRIES };
})();
