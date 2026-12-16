/* TV page idle view: after 5 minutes without a remote press, show a dim clock + solar +
   rotating camera that drifts around the screen (avoids OLED burn-in). Any input wakes it,
   and that input is swallowed so it does not also press a tile. Never opens by itself. */
(function (root) {
  const IDLE_MS = 5 * 60 * 1000;
  const DRIFT_MS = 60 * 1000;
  const CAM_MS = 20 * 1000;
  const REFRESH_MS = 5 * 1000;
  // Corners, edges and centre, visited in an order that never repeats back-to-back.
  const SPOTS = [[0, 0], [50, 50], [100, 100], [100, 0], [50, 100], [0, 100], [50, 0], [100, 50], [0, 50]];

  function shouldIdle(lastInput, now) {
    return now - lastInput >= IDLE_MS;
  }

  function driftPosition(step) {
    const s = SPOTS[Math.max(0, step) % SPOTS.length];
    return { x: s[0], y: s[1] };
  }

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = { IDLE_MS, shouldIdle, driftPosition };
    return;
  }

  /* ---------- browser only ---------- */
  const doc = root.document;
  const $ = id => doc.getElementById(id);
  let lastInput = Date.now();
  let idle = false;
  let step = 0;
  let timers = [];

  const copy = (to, from) => { $(to).textContent = ($(from) && $(from).textContent) || ''; };

  function refresh() {
    copy('tv-idle-time', 'tv-time');
    copy('tv-idle-date', 'tv-date');
    const pv = $('tv-pv').textContent;
    const soc = $('tv-soc').textContent;
    $('tv-idle-power').textContent = pv && pv !== '—' ? `Solar ${pv}  ·  Battery ${soc}` : '';
    copy('tv-idle-grid', 'tv-gridv');
    $('tv-idle-grid').dataset.up = $('tv-gridv').dataset.up || '1';
    const img = $('tv-cam-img');
    const camOk = $('tile-camera').dataset.state === 'ok' && img.getAttribute('src');
    if (camOk) $('tv-idle-cam').src = img.src;
    $('tv-idle-cam').hidden = !camOk;
    copy('tv-idle-cam-label', 'tv-cam-label');
    const alarm = !$('tv-alarm').hidden;
    $('tv-idle-alarm').hidden = !alarm;
    $('tv-idle').classList.toggle('tv-idle--alarm', alarm);
  }

  function drift() {
    const p = driftPosition(step++);
    const card = $('tv-idle-card');
    card.style.left = `${p.x}%`;
    card.style.top = `${p.y}%`;
    card.style.transform = `translate(-${p.x}%, -${p.y}%)`;
  }

  function enter() {
    if (idle || !$('tv-cam-full').hidden) return;
    idle = true;
    step = 0;
    refresh();
    drift();
    $('tv-idle').hidden = false;
    timers = [
      root.setInterval(refresh, REFRESH_MS),
      root.setInterval(drift, DRIFT_MS),
      root.setInterval(() => root.tvApi && root.tvApi.switchCam(1), CAM_MS),
    ];
  }

  function exit() {
    idle = false;
    timers.forEach(t => root.clearInterval(t));
    timers = [];
    $('tv-idle').hidden = true;
  }

  let px = null;
  let py = null;

  function onInput(e) {
    if (e.type === 'mousemove') {
      // Browsers can send mousemove when the page changes under a still pointer: only real moves count.
      const moved = px === null || Math.abs(e.screenX - px) + Math.abs(e.screenY - py) > 8;
      px = e.screenX;
      py = e.screenY;
      if (!moved) return;
    }
    lastInput = Date.now();
    if (!idle) return;
    exit();
    if (e.type === 'keydown' || e.type === 'click') {
      e.preventDefault();
      e.stopImmediatePropagation();
    }
  }

  function init() {
    ['keydown', 'click', 'mousemove', 'wheel', 'touchstart'].forEach(t =>
      doc.addEventListener(t, onInput, { capture: true, passive: t !== 'keydown' && t !== 'click' }));
    root.setInterval(() => { if (!idle && shouldIdle(lastInput, Date.now())) enter(); }, 15000);
    root.tvIdle = { enter, exit };
  }

  if (doc.readyState === 'loading') doc.addEventListener('DOMContentLoaded', init);
  else init();
})(typeof window !== 'undefined' ? window : globalThis);
