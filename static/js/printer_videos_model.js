/* Printer timelapse gallery: pure helpers (no DOM). Used by printer_videos.js and node tests.
 * Files on the NAS are "<YYYYmmdd-HHMMSS>_<title>.mp4" (+ optional ".jpg" thumbnail), listed by
 * nginx autoindex JSON at /cctv/clips/printers/<printer>/ (see printer_videos.py). */
(function (root) {
  'use strict';
  const PRINTERS = { snapmaker_u1: 'Snapmaker U1', elegoo_cc2: 'Elegoo CC2' };
  const NAME_RE = /^(\d{4})(\d{2})(\d{2})-(\d{2})(\d{2})(\d{2})_([A-Za-z0-9._+()-]{1,150})\.mp4$/;
  const DUR_RE = /^(\d+h)?(\d+m)?(\d+s)?$/;
  const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

  function listUrl(printer) { return `/cctv/clips/printers/${printer}/`; }
  function fileUrl(printer, file) { return listUrl(printer) + encodeURIComponent(file); }

  /* "G-Clamp-deeper_PETG_2h14m" -> { title: "G-Clamp deeper", tags: ["PETG"], duration: "2h14m" } */
  function splitTitle(raw) {
    const parts = String(raw).split('_').filter(Boolean);
    let duration = '';
    const last = parts[parts.length - 1] || '';
    if (parts.length > 1 && last && DUR_RE.test(last)) duration = parts.pop();
    // Spaces were saved as "-": "G-Clamp-deeper" -> "G-Clamp deeper", "Neat-Esboo" -> "Neat Esboo".
    const unspace = t => t.replace(/([a-z]{2})-(?=[A-Z])/g, '$1 ').replace(/-(?=[a-z])/g, ' ');  // no lookbehind: old Safari
    if (parts.length > 2) {  // slicer names like "ECC2_0.4_..._speed_0.24": keep them whole
      return { title: unspace(parts.join(' ')), tags: [], duration };
    }
    return { title: unspace(parts.shift() || 'Print'), tags: parts, duration };
  }

  function parseName(file) {
    const m = NAME_RE.exec(String(file || ''));
    if (!m) return null;
    const [, y, mo, d, h, mi, s, rest] = m;
    const month = MONTHS[Number(mo) - 1];
    if (!month) return null;
    const base = file.slice(0, -4);
    return Object.assign({
      file, base, sortKey: `${y}${mo}${d}${h}${mi}${s}`,
      when: `${Number(d)} ${month} ${y}, ${h}:${mi}`,
    }, splitTitle(rest));
  }

  /* nginx autoindex JSON -> newest-first list of videos, each with thumb (file name or ""). */
  function parseListing(json) {
    const rows = Array.isArray(json) ? json : [];
    const jpgs = new Set(rows.filter(r => r && r.type === 'file' && /\.jpg$/.test(r.name)).map(r => r.name));
    const out = [];
    for (const r of rows) {
      if (!r || r.type !== 'file') continue;
      const v = parseName(r.name);
      if (!v) continue;
      v.size = Number(r.size) || 0;
      v.thumb = jpgs.has(`${v.base}.jpg`) ? `${v.base}.jpg` : '';
      out.push(v);
    }
    return out.sort((a, b) => (a.sortKey < b.sortKey ? 1 : a.sortKey > b.sortKey ? -1 : 0));
  }

  function fmtSize(bytes) {
    const n = Number(bytes) || 0;
    if (n >= 1e9) return `${(n / 1e9).toFixed(1)} GB`;
    if (n >= 1e6) return `${(n / 1e6).toFixed(1)} MB`;
    return `${Math.max(1, Math.round(n / 1e3))} KB`;
  }

  function fmtAgo(epochSecs, nowMs) {
    if (!epochSecs) return 'not yet';
    const mins = Math.max(0, Math.round(((nowMs || Date.now()) / 1000 - epochSecs) / 60));
    if (mins < 1) return 'just now';
    if (mins < 60) return `${mins} min ago`;
    const hrs = Math.round(mins / 60);
    return hrs < 48 ? `${hrs} h ago` : `${Math.round(hrs / 24)} days ago`;
  }

  /* One line for the sheet: when the printer was last checked and what happened. */
  function syncLine(status, printer, nowMs) {
    if (!status || !status.printers || !status.printers[printer]) return '';
    if (!status.enabled) return 'Automatic copying is off.';
    if (status.running) return 'Checking the printers for new videos…';
    const p = status.printers[printer];
    if (!p.last_run) return 'Not checked yet. The printers are checked every 10 minutes.';
    return `Last check ${fmtAgo(p.last_run, nowMs)}: ${p.result}`;
  }

  const api = { PRINTERS, listUrl, fileUrl, splitTitle, parseName, parseListing, fmtSize, fmtAgo, syncLine };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.printerVideosModel = api;
})(typeof window !== 'undefined' ? window : globalThis);
