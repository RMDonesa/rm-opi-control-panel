/* Player sheet for the CCTV clip gallery (cctv_clips.js).
 * HD = the camera's full stream (HEVC on cam_54/79, which some browsers can't decode),
 * SD = the small H.264 copy. Plays HD first and falls back to SD if the browser fails. */
(function () {
  'use strict';

  function create(host, M) {
    const el = (tag, cls, text) => {
      const n = document.createElement(tag);
      if (cls) n.className = cls;
      if (text != null) n.textContent = text;
      return n;
    };
    const box = el('section', 'cc-player');
    box.hidden = true;
    box.setAttribute('role', 'dialog');
    box.setAttribute('aria-label', 'Clip player');
    const head = el('div', 'cc-head');
    const title = el('h3', 'cc-title', '');
    const close = el('button', 'cc-icon', '×');
    close.type = 'button'; close.setAttribute('aria-label', 'Close player');
    close.onclick = () => api.close();
    head.append(title, close);
    const video = el('video', 'cc-video');
    video.controls = true; video.playsInline = true; video.muted = true; video.preload = 'metadata';
    video.setAttribute('playsinline', '');
    const note = el('div', 'cc-note', '');
    note.setAttribute('role', 'status');
    const bar = el('div', 'cc-bar');
    const hd = el('button', 'cc-chip', 'HD');
    const sd = el('button', 'cc-chip', 'SD');
    hd.type = sd.type = 'button';
    const dl = el('a', 'cc-dl', '⬇ Download');
    bar.append(hd, sd, dl);
    box.append(head, video, note, bar);
    host.append(box);

    let cur = null;
    let mode = 'hd';

    function setMode(m, why) {
      mode = m;
      const name = m === 'hd' ? cur.name : M.sdName(cur.name);
      const url = M.clipUrl(cur.day, name);
      hd.setAttribute('aria-pressed', String(m === 'hd'));
      sd.setAttribute('aria-pressed', String(m === 'sd'));
      hd.disabled = !cur.full; sd.disabled = !cur.sd;
      const dlName = cur.full ? cur.name : M.sdName(cur.name); // download the full clip when there is one
      dl.href = M.clipUrl(cur.day, dlName); dl.setAttribute('download', dlName);
      note.textContent = why || 'Loading…';
      note.className = why ? 'cc-note cc-note--warn' : 'cc-note';
      video.src = url;
      video.load();
      const p = video.play();
      if (p && p.catch) p.catch(() => {});
    }

    async function failed() {
      if (!cur) return;
      if (mode === 'hd' && cur.sd) {
        const clip = cur;
        // A 404 means the full file is gone; anything else is the browser (HEVC) failing.
        const r = await fetch(M.clipUrl(clip.day, clip.name), { method: 'HEAD', credentials: 'same-origin' }).catch(() => null);
        if (cur !== clip) return;
        if (r && r.status === 404) clip.full = false;
        setMode('sd', clip.full
          ? 'This browser can’t play the full-quality video, so the small copy is playing. Download gets the full one.'
          : 'The full-quality file isn’t available, so the small copy is playing.');
        return;
      }
      note.textContent = 'Can’t play this clip here. It may have been removed (clips are kept 30 days).';
      note.className = 'cc-note cc-note--error';
    }

    video.addEventListener('error', failed);
    video.addEventListener('loadedmetadata', () => {
      if (!video.videoWidth) { failed(); return; }
      if (note.textContent === 'Loading…') note.textContent = '';
    });
    hd.onclick = () => cur && cur.full && setMode('hd');
    sd.onclick = () => cur && cur.sd && setMode('sd');

    const api = {
      open(clip) {
        cur = { ...clip };
        const when = clip.time ? ` · ${clip.time.slice(0, 5)}` : '';
        title.textContent = `${clip.cam}${clip.kind ? ` · ${M.kindLabel(clip.kind)}` : ''}${when} · ${clip.day}`;
        box.hidden = false;
        setMode(cur.full ? 'hd' : 'sd');
        close.focus();
      },
      close() {
        if (box.hidden) return;
        box.hidden = true;
        cur = null;
        video.pause();
        video.removeAttribute('src');
        video.load(); // stop downloading
      },
      isOpen: () => !box.hidden,
    };
    return api;
  }

  window.cctvClipsPlayer = { create };
})();
