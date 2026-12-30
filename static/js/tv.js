/* TV page (/tv): big tiles for a remote control. View only: reads /api/glance and
   /api/cctv_frame, never changes anything. Pure helpers are exported for node tests. */
(function (root) {
  // Until /api/cctv_cameras answers
  let CAMS = ['cam_49', 'cam_54', 'cam_79', 'cam_93', 'cam_91'].map(id => ({ id, name: '' }));
  const STALE_MS = 3 * 60 * 1000; // solar updates every ~60 s on the server
  const GLANCE_MS = 10000;
  const FRAME_MS = 2000;

  function moveFocus(i, key, cols, count) {
    const col = i % cols;
    if (key === 'ArrowRight') return col < cols - 1 && i + 1 < count ? i + 1 : i;
    if (key === 'ArrowLeft') return col > 0 ? i - 1 : i;
    if (key === 'ArrowDown') return i + cols < count ? i + cols : (Math.floor(i / cols) < Math.floor((count - 1) / cols) ? count - 1 : i);
    if (key === 'ArrowUp') return i - cols >= 0 ? i - cols : i;
    return i;
  }

  const watts = n => `${Math.round(Number(n) || 0).toLocaleString('en-US')} W`;

  function solarView(s, tracker, now) {
    if (!s || !Object.keys(s).length) return { state: 'empty', tracker };
    const stamp = s.last_updated || '';
    const t = tracker && tracker.stamp === stamp ? tracker : { stamp, since: now };
    return {
      state: now - t.since > STALE_MS ? 'stale' : 'ok',
      tracker: t,
      pv: watts(s.pv),
      load: watts(s.load),
      soc: Math.round(Number(s.soc) || 0),
      gridUp: Number(s.grid_v) > 150,
      gridV: Math.round(Number(s.grid_v) || 0),
      estimate: s.time_left ? `${s.time_left} ${s.estimate_label || ''}`.trim() : '',
      updated: stamp,
    };
  }

  function ispView(isp) {
    return ['PLDT', 'DITO', 'Converge'].map(name => ({ name, up: !!isp && isp[name] === 'online' }));
  }

  // "Garden · 4 of 5", or "Camera 4 of 5" while the name is unknown.
  const camLabel = (cams, i) => (cams[i].name ? `${cams[i].name} · ${i + 1} of ${cams.length}` : `Camera ${i + 1} of ${cams.length}`);

  // The advisor's headline (same words as Home). Nothing while the data is old: it would mislead.
  function adviceView(advice, state) {
    if (state !== 'ok' || !advice || !advice.ready || !advice.headline) return { text: '', level: '' };
    return { text: advice.headline, level: ['good', 'caution', 'low'].includes(advice.level) ? advice.level : 'caution' };
  }

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = { moveFocus, solarView, ispView, camLabel, adviceView };
    return;
  }

  /* ---------- browser only ---------- */
  const $ = id => root.document.getElementById(id);
  let tracker = null;
  let camIdx = 0;
  let frameTimer = null;
  let glanceTimer = null;

  function setTile(id, state) {
    const el = $(id);
    if (el) el.dataset.state = state;
  }

  function renderClock() {
    const d = new Date();
    $('tv-time').textContent = d.toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit' });
    $('tv-date').textContent = d.toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric' });
  }

  function renderGlance(res) {
    const v = solarView(res.solar, tracker, Date.now());
    tracker = v.tracker;
    setTile('tile-solar', v.state);
    setTile('tile-battery', v.state);
    if (v.state !== 'empty') {
      $('tv-pv').textContent = v.pv;
      $('tv-load').textContent = `House ${v.load}`;
      $('tv-soc').textContent = `${v.soc}%`;
      $('tv-soc-bar').style.width = `${Math.min(100, Math.max(0, v.soc))}%`;
      $('tv-estimate').textContent = v.estimate;
      $('tv-gridv').textContent = v.gridUp ? `Grid on · ${v.gridV} V` : 'Grid off (brownout)';
      $('tv-gridv').dataset.up = v.gridUp ? '1' : '0';
      $('tv-updated').textContent = v.state === 'stale' ? `Old data · ${v.updated}` : `Updated ${v.updated}`;
    }
    const advice = adviceView(res.power_advice, v.state);
    $('tv-advice').textContent = advice.text;
    $('tv-advice').dataset.level = advice.level;
    $('tv-advice').hidden = !advice.text;
    $('tv-isp').innerHTML = '';
    ispView(res.isp).forEach(x => {
      const li = root.document.createElement('li');
      li.dataset.up = x.up ? '1' : '0';
      li.textContent = `${x.name} ${x.up ? 'online' : 'offline'}`;
      $('tv-isp').appendChild(li);
    });
    setTile('tile-internet', 'ok');
    $('tv-alarm').hidden = !res.emergency_running;
  }

  function pollGlance() {
    root.fetch('/api/glance', { credentials: 'same-origin', cache: 'no-store' })
      .then(r => {
        if (r.status === 401) { root.location.href = '/'; throw new Error('signed out'); }
        if (!r.ok) throw new Error(`HTTP ${r.status}`);
        return r.json();
      })
      .then(renderGlance)
      .catch(() => ['tile-solar', 'tile-battery', 'tile-internet'].forEach(id => setTile(id, 'error')));
  }

  function paintCamLabel() {
    const label = camLabel(CAMS, camIdx);
    $('tv-cam-label').textContent = label;
    $('tv-cam-full-label').textContent = `${label}  ·  ◀ ▶ to switch, Back to close`;
  }

  function loadFrame() {
    const imgs = [$('tv-cam-img'), $('tv-cam-full-img')];
    const cam = CAMS[camIdx].id;
    const probe = new root.Image();
    probe.onload = () => {
      imgs.forEach(img => { img.src = probe.src; });
      setTile('tile-camera', 'ok');
      $('tv-cam-full').dataset.state = 'ok';
    };
    probe.onerror = () => {
      setTile('tile-camera', 'error');
      $('tv-cam-full').dataset.state = 'error';
      loadCams(); // it may have left the CCTV list (Settings → CCTV)
    };
    probe.src = `/api/cctv_frame/${cam}?t=${Date.now()}`;
    paintCamLabel();
  }

  function loadCams() {
    root.fetch('/api/cctv_cameras', { credentials: 'same-origin' })
      .then(r => (r.ok ? r.json() : null))
      .then(data => {
        // Cameras at another place would stream all day here, over a slow link
        const list = ((data && data.cams) || []).filter(c => !c.remote).map(c => ({ id: c.id, name: String(c.name || '') }));
        if (!list.length) return;
        const now = list.findIndex(c => c.id === CAMS[camIdx].id);
        CAMS = list;
        camIdx = Math.max(0, now);
        paintCamLabel();
      })
      .catch(() => {}); // keep the list we have
  }

  function switchCam(step) {
    camIdx = (camIdx + step + CAMS.length) % CAMS.length;
    [$('tv-cam-img'), $('tv-cam-full-img')].forEach(img => img.removeAttribute('src')); // never show the old camera
    setTile('tile-camera', 'loading');
    loadFrame();
  }

  function startTimers() {
    stopTimers();
    pollGlance();
    loadFrame();
    glanceTimer = root.setInterval(() => { pollGlance(); renderClock(); }, GLANCE_MS);
    frameTimer = root.setInterval(loadFrame, FRAME_MS);
  }

  function stopTimers() {
    root.clearInterval(glanceTimer);
    root.clearInterval(frameTimer);
  }

  const tiles = () => Array.from(root.document.querySelectorAll('.tv-tile'));
  const cols = () => Number(getComputedStyle($('tv-grid')).getPropertyValue('--tv-cols')) || 3;
  const isBack = e => e.key === 'Escape' || e.key === 'Backspace' || e.key === 'GoBack' || e.keyCode === 461;

  function openCamera() {
    $('tv-cam-full').hidden = false;
    $('tv-cam-close').focus();
  }

  function closeCamera() {
    $('tv-cam-full').hidden = true;
    $('tile-camera').focus();
  }

  function onKey(e) {
    if (!$('tv-cam-full').hidden) {
      if (e.key === 'ArrowLeft') switchCam(-1);
      else if (e.key === 'ArrowRight') switchCam(1);
      else if (isBack(e) || e.key === 'Enter') closeCamera();
      else return;
      e.preventDefault();
      return;
    }
    const list = tiles();
    const cur = Math.max(0, list.indexOf(root.document.activeElement));
    if (!e.key.startsWith('Arrow')) return;
    e.preventDefault();
    list[moveFocus(cur, e.key, cols(), list.length)].focus();
  }

  function init() {
    renderClock();
    loadCams();
    $('tile-camera').addEventListener('click', openCamera);
    $('tv-cam-close').addEventListener('click', closeCamera);
    root.document.addEventListener('keydown', onKey);
    root.document.addEventListener('visibilitychange', () => (root.document.hidden ? stopTimers() : startTimers()));
    root.tvApi = { switchCam };
    startTimers();
    tiles()[0].focus();
  }

  if (root.document.readyState === 'loading') root.document.addEventListener('DOMContentLoaded', init);
  else init();
})(typeof window !== 'undefined' ? window : globalThis);
