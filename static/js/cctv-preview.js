/* CCTV no-tap preview (used by cctv-player.js).
 * iOS Safari sometimes refuses to autoplay even muted video until the user touches the
 * page (e.g. opening a ?cam= link directly). Images never need a tap, so while video is
 * blocked we show a frame from /api/cctv_frame/<cam> about once a second. The first touch
 * starts real video (cctv-player.js armGestureUnlock) and stop() removes the preview. */
(function () {
  'use strict';
  const FRAME_GAP_MS = 800;     // wait after each frame before asking for the next
  const ERROR_GAP_MS = 3000;
  const MAX_PREVIEW_MS = 10 * 60 * 1000; // stop polling the NAS if nobody taps

  function camIdFromUrl(url) {
    const m = /\/cctv\/(cam_\d+)_/.exec(url || '');
    return m ? m[1] : '';
  }

  function start(t) {
    if (t.preview) return;
    const cam = camIdFromUrl(t.url);
    const card = t.video.closest('.cctv-card') || t.video.parentElement;
    if (!cam || !card) return;

    const img = document.createElement('img');
    img.alt = '';
    img.className = t.video.className;
    img.style.zIndex = '5';
    img.style.display = 'none';

    const badge = document.createElement('div');
    badge.className = 'absolute top-2 left-2 z-10 px-2 py-1 rounded bg-gray-900/80 border border-teal-500/40 text-[10px] font-mono font-bold tracking-wider text-teal-300 pointer-events-none';
    badge.textContent = 'PREVIEW · TAP FOR LIVE VIDEO';
    badge.style.display = 'none';

    card.appendChild(img);
    card.appendChild(badge);
    const p = { img, badge, stopped: false, timer: null, startedAt: Date.now() };
    t.preview = p;

    const next = () => {
      if (p.stopped) return;
      if (Date.now() - p.startedAt > MAX_PREVIEW_MS) return;
      if (document.hidden) { p.timer = setTimeout(next, ERROR_GAP_MS); return; }
      const im = new Image();
      im.onload = () => {
        if (p.stopped) return;
        img.src = im.src;
        img.className = t.video.className; // follow grid/fullscreen layout changes
        if (img.style.display === 'none') {
          img.style.display = '';
          badge.style.display = '';
          if (t.ui) t.ui.style.display = 'none';
        }
        p.timer = setTimeout(next, FRAME_GAP_MS);
      };
      im.onerror = () => { if (!p.stopped) p.timer = setTimeout(next, ERROR_GAP_MS); };
      im.src = '/api/cctv_frame/' + cam + '?t=' + Date.now();
    };
    next();
  }

  function stop(t) {
    const p = t && t.preview;
    if (!p) return;
    p.stopped = true;
    clearTimeout(p.timer);
    p.img.remove();
    p.badge.remove();
    if (t.ui) t.ui.style.display = '';
    t.preview = null;
  }

  window.cctvPreview = { start, stop };
})();
