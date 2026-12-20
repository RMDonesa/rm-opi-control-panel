/* Printer timelapse gallery ("🎞 Videos" on each printer card, all members).
 * Videos are copied printer -> NAS by printer_videos.py and read straight from the NAS through
 * NPM /cctv/clips/printers/<printer>/ (never through the Pi). Admins get "Check now" and Delete.
 * Pure logic lives in printer_videos_model.js (window.printerVideosModel). */
(function () {
  'use strict';
  const M = window.printerVideosModel;
  const st = { printer: null, videos: [], status: null, ui: null, lastFocus: null };

  const el = (tag, cls, text) => {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  };
  const btn = (cls, text, label) => {
    const b = el('button', cls, text);
    b.type = 'button';
    if (label) b.setAttribute('aria-label', label);
    return b;
  };

  async function getJson(url, opts) {
    const r = await fetch(url, Object.assign({ credentials: 'same-origin', cache: 'no-store' }, opts || {}));
    if (r.status === 404) return null;
    if (r.status === 401 || r.status === 403) throw new Error('login');
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    return r.json();
  }

  function build() {
    if (st.ui) return st.ui;
    const sheet = el('div', 'pv-sheet');
    sheet.hidden = true;
    sheet.setAttribute('role', 'dialog');
    sheet.setAttribute('aria-modal', 'true');
    sheet.setAttribute('aria-labelledby', 'pv-title');
    const box = el('div', 'pv-box');
    const head = el('div', 'pv-head');
    const title = el('h3', 'pv-title');
    title.id = 'pv-title';
    const check = btn('pv-btn', '↻ Check now', 'Check the printer for new videos now');
    check.hidden = true;
    check.onclick = checkNow;
    const close = btn('pv-icon', '×', 'Close videos');
    close.onclick = closeSheet;
    head.append(title, check, close);
    const sync = el('p', 'pv-sync');
    sync.setAttribute('role', 'status');
    const body = el('div', 'pv-body');
    const player = el('div', 'pv-player');
    player.hidden = true;
    box.append(head, sync, player, body);
    sheet.append(box);
    sheet.addEventListener('click', e => { if (e.target === sheet) closeSheet(); });
    sheet.addEventListener('keydown', e => { if (e.key === 'Escape') closeSheet(); });
    document.body.append(sheet);
    st.ui = { sheet, title, check, sync, body, player, close };
    return st.ui;
  }

  function stateMsg(text, isError, retry) {
    const ui = st.ui;
    ui.body.replaceChildren();
    const p = el('div', isError ? 'pv-state pv-state--error' : 'pv-state', text);
    if (retry) {
      const b = btn('pv-btn', 'Try again');
      b.onclick = load;
      p.append(el('br'), b);
    }
    ui.body.append(p);
  }

  function tile(v) {
    const b = btn('pv-tile', null, `Play ${v.title}, ${v.when}`);
    const thumb = el('span', 'pv-thumb');
    if (v.thumb) {
      const img = el('img');
      img.loading = 'lazy'; img.decoding = 'async'; img.alt = '';
      img.src = M.fileUrl(st.printer, v.thumb);
      img.onerror = () => img.remove();
      thumb.append(img);
    } else if (!(window.liteMode && window.liteMode.on)) {
      thumb.dataset.preview = M.fileUrl(st.printer, v.file);  // first frame, loaded when visible
    }
    thumb.append(el('span', 'pv-play', '▶'));
    const meta = el('span', 'pv-meta');
    meta.append(el('span', 'pv-name', v.title), el('span', 'pv-when', v.when));
    const tags = el('span', 'pv-tags');
    [...v.tags.slice(0, 2), v.duration, M.fmtSize(v.size)].filter(Boolean)
      .forEach(t => tags.append(el('span', 'pv-tag', t)));
    meta.append(tags);
    b.append(thumb, meta);
    b.onclick = () => play(v);
    return b;
  }

  function render() {
    const ui = st.ui;
    if (!st.videos.length) {
      stateMsg('No videos saved yet. Finished prints are copied to the NAS within about 10 minutes.');
      return;
    }
    const grid = el('div', 'pv-grid');
    st.videos.forEach(v => grid.append(tile(v)));
    ui.body.replaceChildren(grid);
    watchPreviews(grid);
  }

  /* Tiles without a thumbnail show the video's first second, fetched only once scrolled into view. */
  function watchPreviews(grid) {
    const boxes = grid.querySelectorAll('[data-preview]');
    if (!boxes.length || !('IntersectionObserver' in window)) return;
    const io = new IntersectionObserver(entries => entries.forEach(en => {
      if (!en.isIntersecting) return;
      io.unobserve(en.target);
      const v = el('video', 'pv-thumb-video');
      v.muted = true; v.playsInline = true; v.preload = 'metadata';
      v.setAttribute('aria-hidden', 'true');
      v.src = `${en.target.dataset.preview}#t=1`;
      v.onerror = () => v.remove();
      en.target.prepend(v);
    }), { root: st.ui.sheet.querySelector('.pv-box'), rootMargin: '200px' });
    boxes.forEach(b => io.observe(b));
  }

  function play(v) {
    const ui = st.ui;
    const url = M.fileUrl(st.printer, v.file);
    ui.player.replaceChildren();
    const video = el('video', 'pv-video');
    video.controls = true; video.playsInline = true; video.preload = 'metadata';
    video.setAttribute('playsinline', '');
    if (v.thumb) video.poster = M.fileUrl(st.printer, v.thumb);
    video.src = url;
    const note = el('p', 'pv-note', `${v.title} · ${v.when}`);
    video.onerror = () => { note.textContent = 'This video could not be played. Try Download.'; note.className = 'pv-note pv-note--error'; };
    const bar = el('div', 'pv-bar');
    const back = btn('pv-btn', '← All videos');
    back.onclick = stopPlayer;
    const dl = el('a', 'pv-btn pv-btn--accent', '⬇ Download');
    dl.href = url; dl.setAttribute('download', v.file);
    bar.append(back, dl);
    if (st.status && st.status.is_admin) {
      const del = btn('pv-btn pv-btn--danger', 'Delete');
      del.onclick = () => removeVideo(v, del);
      bar.append(del);
    }
    ui.player.append(video, note, bar);
    ui.player.hidden = false;
    ui.body.hidden = true;
    back.focus();
  }

  function stopPlayer() {
    const ui = st.ui;
    const v = ui.player.querySelector('video');
    if (v) { v.pause(); v.removeAttribute('src'); v.load(); }
    ui.player.hidden = true;
    ui.player.replaceChildren();
    ui.body.hidden = false;
  }

  async function removeVideo(v, button) {
    if (!window.confirm(`Delete "${v.title}" (${v.when}) from the NAS? This cannot be undone.`)) return;
    button.disabled = true;
    try {
      const res = await getJson('/api/printer_videos/delete', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ printer: st.printer, name: v.base }),
      });
      if (!res || !res.success) throw new Error((res && res.error) || 'failed');
      st.videos = st.videos.filter(x => x.file !== v.file);
      stopPlayer();
      render();
    } catch (e) {
      button.disabled = false;
      window.alert('Could not delete the video. Please try again.');
    }
  }

  async function loadStatus() {
    try {
      st.status = await getJson('/api/printer_videos/status');
    } catch (e) {
      st.status = null;
    }
    const ui = st.ui;
    ui.sync.textContent = M.syncLine(st.status, st.printer);
    ui.check.hidden = !(st.status && st.status.is_admin && st.status.enabled);
  }

  async function load() {
    stateMsg('Loading videos…');
    loadStatus();
    try {
      const json = await getJson(M.listUrl(st.printer));
      st.videos = M.parseListing(json);
      render();
    } catch (e) {
      stateMsg(e.message === 'login' ? 'Please sign in again to see the videos.'
        : 'Could not reach the video storage (NAS).', true, true);
    }
  }

  async function checkNow() {
    const ui = st.ui;
    ui.check.disabled = true;
    try {
      await getJson('/api/printer_videos/sync', { method: 'POST' });
      ui.sync.textContent = 'Checking the printers for new videos…';
      setTimeout(() => { if (!ui.sheet.hidden) load(); }, 20000);
    } catch (e) {
      ui.sync.textContent = 'Could not start the check.';
    } finally {
      setTimeout(() => { ui.check.disabled = false; }, 20000);
    }
  }

  function openPrinterVideos(printer) {
    if (!M.PRINTERS[printer]) return;
    const ui = build();
    st.printer = printer;
    st.lastFocus = document.activeElement;
    ui.title.textContent = `${M.PRINTERS[printer]} videos`;
    ui.sync.textContent = '';
    stopPlayer();
    ui.sheet.hidden = false;
    document.documentElement.classList.add('pv-open');
    ui.close.focus();
    load();
  }

  function closeSheet() {
    if (!st.ui || st.ui.sheet.hidden) return;
    stopPlayer();
    st.ui.sheet.hidden = true;
    document.documentElement.classList.remove('pv-open');
    if (st.lastFocus && st.lastFocus.focus) st.lastFocus.focus();
  }

  window.openPrinterVideos = openPrinterVideos;
  window.closePrinterVideos = closeSheet;
})();
