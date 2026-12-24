/* CCTV clip gallery inside #cctv-tab ("🎞 Clips" button): saved NAS alarm/emergency clips,
 * grouped by day and event, with kind chips and an in-page player (HD/SD, download).
 * Video bytes come straight from the NAS via NPM /cctv/clips/ (never through the Pi).
 * Deep link from Telegram: /?clip=<day>/<file>#cctv-tab opens that clip once signed in.
 * Logic lives in cctv_clips_model.js (window.cctvClipsModel). */
(function () {
  'use strict';
  const M = window.cctvClipsModel;
  const DAYS_PER_PAGE = 3;
  const CHIPS = [['all', 'All'], ['human', 'Person'], ['motion', 'Motion'], ['earthquake', 'Quake'], ['fire', 'Fire'], ['manual', 'Manual']];
  const st = { days: [], loaded: 0, clips: [], chip: 'all', busy: false, built: false };
  let ui = {};
  let player = null;

  const el = (tag, cls, text) => {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  };

  // Same name as on the live camera: the light's nickname first, then the camera list
  const camName = (cam) => M.camLabel(cam, ((window.activeCctvTuyaMaps || {})[cam] || {}).nickname
    || (window.cctvViews && window.cctvViews.name(cam)));

  async function getJson(url) {
    const r = await fetch(url, { credentials: 'same-origin', cache: 'no-store' });
    if (r.status === 404) return null;
    if (r.status === 401 || r.status === 403) throw new Error('login');
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    return r.json();
  }

  function build() {
    if (st.built) return;
    const host = document.getElementById('cctv-tab');
    const sheet = el('section', 'cc-sheet');
    sheet.id = 'cctv-clips';
    sheet.hidden = true;
    sheet.setAttribute('aria-label', 'Saved clips');
    const head = el('div', 'cc-head');
    head.append(el('h3', 'cc-title', 'Saved clips'));
    const refresh = el('button', 'cc-icon', '↻');
    refresh.type = 'button'; refresh.title = 'Refresh'; refresh.setAttribute('aria-label', 'Refresh clips');
    refresh.onclick = () => reload();
    const close = el('button', 'cc-icon', '×');
    close.type = 'button'; close.setAttribute('aria-label', 'Close clips');
    close.onclick = () => closeCctvClips();
    head.append(refresh, close);
    const chips = el('div', 'cc-chips');
    chips.setAttribute('role', 'group');
    chips.setAttribute('aria-label', 'Filter by alarm kind');
    CHIPS.forEach(([key, label]) => {
      const b = el('button', 'cc-chip', label);
      b.type = 'button'; b.dataset.chip = key;
      b.setAttribute('aria-pressed', String(key === st.chip));
      b.onclick = () => { st.chip = key; render(); };
      chips.append(b);
    });
    const list = el('div', 'cc-list');
    list.setAttribute('aria-live', 'polite');
    const more = el('button', 'cc-more', 'Older days');
    more.type = 'button'; more.hidden = true;
    more.onclick = () => loadMore();
    sheet.append(head, chips, list, more);
    host.append(sheet);
    ui = { sheet, chips, list, more };
    player = window.cctvClipsPlayer.create(host, M);
    st.built = true;
  }

  function stateLine(cls, text, retry) {
    ui.list.replaceChildren();
    const box = el('div', `cc-state ${cls}`, text);
    if (retry) {
      const b = el('button', 'cc-chip', 'Retry');
      b.type = 'button'; b.onclick = () => reload();
      box.append(document.createElement('br'), b);
    }
    ui.list.append(box);
  }

  function dayLabel(day) {
    const d = new Date(`${day}T12:00:00`);
    const today = new Date(); today.setHours(12, 0, 0, 0);
    const diff = Math.round((today - d) / 86400000);
    if (diff === 0) return 'Today';
    if (diff === 1) return 'Yesterday';
    return d.toLocaleDateString(undefined, { weekday: 'short', day: 'numeric', month: 'short' });
  }

  function render() {
    ui.chips.querySelectorAll('.cc-chip').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.chip === st.chip)));
    ui.more.hidden = st.busy || st.loaded >= st.days.length;
    if (!st.days.length) return stateLine('cc-state--empty', 'No saved clips. Clips are kept for 30 days.');
    const events = M.filterEvents(M.buildIndex(st.clips), st.chip);
    ui.list.replaceChildren();
    if (!events.length) {
      ui.list.append(el('div', 'cc-state cc-state--empty',
        st.chip === 'all' ? 'No clips on these days.' : 'No clips of this kind on these days.'));
    }
    let day = '';
    events.forEach((ev) => {
      if (ev.day !== day) { day = ev.day; ui.list.append(el('h4', 'cc-day', dayLabel(day))); }
      const row = el('div', 'cc-ev');
      row.append(el('span', 'cc-time', ev.time.slice(0, 5)),
        el('span', `cc-kind cc-kind--${ev.kind}`, M.kindLabel(ev.kind)));
      const cams = el('div', 'cc-cams');
      ev.cams.forEach((c) => {
        const b = el('button', 'cc-cam', camName(c.cam));
        b.type = 'button';
        b.setAttribute('aria-label', `Play ${camName(c.cam)} ${M.kindLabel(ev.kind)} at ${ev.time}`);
        b.onclick = () => player.open({ day: ev.day, name: c.name, cam: camName(c.cam), kind: ev.kind, time: ev.time, full: c.full, sd: c.sd });
        cams.append(b);
      });
      row.append(cams);
      ui.list.append(row);
    });
    if (st.busy) ui.list.append(el('div', 'cc-state', 'Loading…'));
  }

  async function loadMore() {
    if (st.busy) return;
    const next = st.days.slice(st.loaded, st.loaded + DAYS_PER_PAGE);
    if (!next.length) return;
    st.busy = true; render();
    try {
      const lists = await Promise.all(next.map((day) => Promise.all([
        getJson(M.listUrl('ssd', day)), getJson(M.listUrl('hdd', day)).catch(() => null),
      ]).then(([a, b]) => M.parseListing(day, a).concat(M.parseListing(day, b)))));
      lists.forEach((l) => { st.clips = st.clips.concat(l); });
      st.loaded += next.length;
      st.busy = false; render();
    } catch (e) {
      st.busy = false;
      stateLine('cc-state--error', e.message === 'login' ? 'Sign-in expired. Reload the page.' : 'Could not load clips.', true);
    }
  }

  async function reload() {
    build();
    Object.assign(st, { days: [], loaded: 0, clips: [], busy: true });
    stateLine('', 'Loading clips…');
    try {
      const [ssd, hdd] = await Promise.all([getJson(M.listUrl('ssd')), getJson(M.listUrl('hdd')).catch(() => null)]);
      st.days = M.mergeDays(ssd, hdd);
      st.busy = false;
      if (st.days.length) await loadMore(); else render();
    } catch (e) {
      st.busy = false;
      stateLine('cc-state--error', e.message === 'login' ? 'Sign-in expired. Reload the page.' : 'Could not reach the NAS clip server.', true);
    }
  }

  window.openCctvClips = function (clip) {
    build();
    ui.sheet.hidden = false;
    if (typeof window.parkCctvStreams === 'function') window.parkCctvStreams(false); // save data
    if (!st.days.length || clip) reload();
    const c = clip && M.parseClipName(clip.day, clip.name);
    if (c) player.open({ day: c.day, name: c.name, cam: camName(c.cam), kind: c.kind, time: c.time, full: true, sd: true });
  };

  window.closeCctvClips = function () {
    if (!st.built) return;
    player.close();
    ui.sheet.hidden = true;
    if (window.cctvPlayer && typeof window.cctvPlayer.resumeGrid === 'function') window.cctvPlayer.resumeGrid();
  };

  // Deep link: keep ?clip= across the sign-in screen, open once the CCTV tab is visible.
  const KEY = 'pendingClip';
  const fromUrl = M.parseClipParam(new URLSearchParams(location.search).get('clip'));
  if (fromUrl) sessionStorage.setItem(KEY, `${fromUrl.day}/${fromUrl.name}`);
  function tryPending() {
    const tab = document.getElementById('cctv-tab');
    const clip = M.parseClipParam(sessionStorage.getItem(KEY));
    if (!clip || !tab || tab.classList.contains('hidden')) return;
    sessionStorage.removeItem(KEY);
    if (/[?&]clip=/.test(location.search)) history.replaceState(null, '', '/#cctv-tab');
    window.openCctvClips(clip);
  }
  document.addEventListener('DOMContentLoaded', () => {
    const tab = document.getElementById('cctv-tab');
    if (!tab) return;
    new MutationObserver(() => {
      if (!tab.classList.contains('hidden')) { tryPending(); return; }
      if (st.built) { player.close(); ui.sheet.hidden = true; } // tab closed: stop any clip
    }).observe(tab, { attributes: true, attributeFilter: ['class'] });
    tryPending();
  });
  document.addEventListener('keydown', (e) => {
    if (e.key !== 'Escape' || !st.built || ui.sheet.hidden) return;
    if (player.isOpen()) player.close(); else window.closeCctvClips();
  });
})();
