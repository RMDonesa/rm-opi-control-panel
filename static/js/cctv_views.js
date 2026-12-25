/* CCTV tab: the camera list (order and names from /api/cctv_cameras) and how many show per page.
 * "All" scrolls through every camera. 1 / 2 / 4 / 6 fill the screen, page by page, and only the
 * cameras on the page are streaming. The choice is kept on this device. Until one is made, lite
 * mode (old phones) starts with 2 per page instead of streaming every camera at once. */
(function (root) {
  'use strict';
  const VIEWS = ['all', '1', '2', '4', '6'];

  /** The view to open with: this device's own choice, else 2 in lite mode, else All. */
  const firstView = (saved, lite) => (VIEWS.includes(String(saved)) ? String(saved) : lite ? '2' : 'all');

  /** ids on this page + the page after clamping. */
  function pageOf(ids, view, page) {
    const size = view === 'all' ? Math.max(ids.length, 1) : Number(view);
    const pages = Math.max(1, Math.ceil(ids.length / size));
    const at = Math.min(Math.max(page, 0), pages - 1);
    return { ids: ids.slice(at * size, (at + 1) * size), page: at, pages };
  }

  const validCams = (list) => (Array.isArray(list) ? list : [])
    .filter((c) => c && /^cam_\d{1,3}$/.test(c.id)).map((c) => ({ id: c.id, name: String(c.name || '') }));

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = { VIEWS, firstView, pageOf, validCams };
    return;
  }

  /* ---------- browser only ---------- */
  const $ = (id) => document.getElementById(id);
  // Used until the first answer from the server is kept on this device.
  const FIRST = ['cam_49', 'cam_54', 'cam_79', 'cam_93', 'cam_91'].map((id) => ({ id, name: '' }));
  const store = {
    get(key) { try { return JSON.parse(localStorage.getItem(key)); } catch (e) { return null; } },
    set(key, value) { try { localStorage.setItem(key, JSON.stringify(value)); } catch (e) {} },
  };

  let cams = validCams(store.get('cctvCams'));
  if (!cams.length) cams = FIRST;
  let view = firstView(store.get('cctvView'), !!(window.liteMode && window.liteMode.on));
  let page = 0;

  const ids = () => cams.map((c) => c.id);
  const cards = () => Array.from(document.querySelectorAll('#dynamic-cctv-grid .cctv-card'));
  const cctvOpen = () => { const t = $('cctv-tab'); return !!t && !t.classList.contains('hidden'); };

  function setCams(list) {
    const next = validCams(list);
    if (!next.length || JSON.stringify(next) === JSON.stringify(cams)) return;
    cams = next;
    store.set('cctvCams', cams);
    window.discoveredCctvBases = ids();
    if (cctvOpen()) renderCctvFrames();
    else destroyAllCctvStreams(); // the kept grid has the old list: draw it again next time
  }

  function refresh() {
    return fetch('/api/cctv_cameras', { credentials: 'same-origin' })
      .then((r) => (r.ok ? r.json() : null))
      .then((data) => { if (data) setCams(data.cams); })
      .catch(() => {}); // offline: keep the list we have
  }

  function paintBar(state) {
    document.querySelectorAll('#cctv-views [data-view]').forEach((b) => {
      b.setAttribute('aria-pressed', String(b.dataset.view === view));
    });
    const pager = $('cctv-pager');
    if (!pager) return;
    pager.hidden = state.pages < 2;
    pager.querySelector('[data-page-label]').textContent = `${state.page + 1} / ${state.pages}`;
    pager.querySelector('[data-step="-1"]').disabled = state.page === 0;
    pager.querySelector('[data-step="1"]').disabled = state.page === state.pages - 1;
  }

  /** Show this page's cameras; stop the streams of the others. */
  function apply() {
    const grid = $('dynamic-cctv-grid');
    const mount = $('cctv-grid-mount');
    const state = pageOf(ids(), view, page);
    page = state.page;
    paintBar(state);
    if (!grid || !mount || grid.querySelector('.is-fullscreen')) return;
    if (view === 'all') { delete mount.dataset.view; } else { mount.dataset.view = view; }
    cards().forEach((card) => {
      const video = card.querySelector('video');
      const on = state.ids.includes(card.dataset.camId);
      card.classList.toggle('hidden', !on);
      if (!video) return;
      if (on && !video._cctv) window.attachCctvHls(video);
      if (!on && video._cctv && window.cctvPlayer) {
        window.cctvPlayer.destroyTile(video);
        video.replaceWith(video.cloneNode(false)); // a clean one, without the old stream's listeners
      }
    });
  }

  function setView(next) {
    if (!VIEWS.includes(next) || next === view) return;
    const first = pageOf(ids(), view, page).ids[0]; // stay on the camera now at the top
    view = next;
    page = view === 'all' ? 0 : Math.floor(Math.max(0, ids().indexOf(first)) / Number(view));
    store.set('cctvView', view);
    apply();
  }

  function init() {
    const bar = $('cctv-views');
    const pager = $('cctv-pager');
    if (!bar || !pager) return;
    bar.addEventListener('click', (e) => {
      const b = e.target.closest('[data-view]');
      if (b) setView(b.dataset.view);
    });
    pager.addEventListener('click', (e) => {
      const b = e.target.closest('[data-step]');
      if (b) { page += Number(b.dataset.step); apply(); }
    });
    paintBar(pageOf(ids(), view, page));
  }

  window.cctvViews = {
    ids, apply, refresh, setCams,
    name: (id) => (cams.find((c) => c.id === id) || {}).name || '',
    shows: (id) => pageOf(ids(), view, page).ids.includes(id),
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})(typeof window !== 'undefined' ? window : globalThis);
