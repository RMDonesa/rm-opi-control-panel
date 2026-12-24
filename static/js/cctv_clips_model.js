/* CCTV clip gallery: pure logic (no DOM), shared by cctv_clips.js and node tests.
 * Clips come from the NAS clip server via NPM /cctv/clips/ (nginx autoindex JSON):
 *   /cctv/clips/ssd/ and /cctv/clips/hdd/      -> day folders (SSD cache, HDD archive)
 *   /cctv/clips/<ssd|hdd>/<day>/               -> files cam_XX_HHMMSS_kind[_sd].mp4
 *   /cctv/clips/f/<day>/<file>                 -> the file, from whichever disk has it
 * "_sd" files are the small H.264 copies; the others are the full camera stream. */
(function (root) {
  'use strict';

  const BASE = '/cctv/clips';
  const DAY_RE = /^\d{4}-\d{2}-\d{2}$/;
  const NAME_RE = /^(cam_\d{1,4})_(\d{2})(\d{2})(\d{2})_([a-z]{1,12})(_sd)?\.mp4$/;
  const EVENT_GAP_SECS = 120;
  const KIND_LABELS = {
    human: 'Person', motion: 'Motion', earthquake: 'Earthquake', fire: 'Fire', firetest: 'Fire test',
    manual: 'Manual',
  };
  const CHIPS = { fire: ['fire', 'firetest'] };

  function parseClipName(day, name) {
    if (!DAY_RE.test(String(day || ''))) return null;
    const mt = NAME_RE.exec(String(name || ''));
    if (!mt) return null;
    const [h, mi, s] = [mt[2], mt[3], mt[4]];
    return {
      day, name, cam: mt[1], time: `${h}:${mi}:${s}`,
      secs: (+h) * 3600 + (+mi) * 60 + (+s), kind: mt[5], sd: !!mt[6],
    };
  }

  function parseListing(day, json) {
    if (!Array.isArray(json)) return [];
    return json
      .filter((e) => e && e.type === 'file')
      .map((e) => parseClipName(day, e.name))
      .filter(Boolean);
  }

  function mergeDays(ssdJson, hddJson) {
    const days = new Set();
    [ssdJson, hddJson].forEach((list) => {
      (Array.isArray(list) ? list : []).forEach((e) => {
        if (e && e.type === 'directory' && DAY_RE.test(e.name)) days.add(e.name);
      });
    });
    return [...days].sort().reverse();
  }

  const camNum = (cam) => parseInt(cam.slice(4), 10);
  const fullName = (c) => c.name.replace(/_sd\.mp4$/, '.mp4');

  /** Clips -> events [{day, time, secs, kind, cams:[{cam, name, full, sd}]}], newest first. */
  function buildIndex(clips) {
    const byKey = new Map();
    (clips || []).forEach((c) => {
      const key = `${c.day}/${fullName(c)}`;
      const entry = byKey.get(key) || { ...c, name: fullName(c), full: false, sd: false };
      if (c.sd) entry.sd = true; else entry.full = true;
      byKey.set(key, entry);
    });
    const sorted = [...byKey.values()].sort((a, b) =>
      (a.day === b.day ? a.secs - b.secs : (a.day < b.day ? -1 : 1)));
    const events = [];
    sorted.forEach((c) => {
      const ev = events.find((e) => e.day === c.day && e.kind === c.kind
        && c.secs - e.secs <= EVENT_GAP_SECS && c.secs >= e.secs
        // the record button tapped twice on one camera: two recordings, not one event
        && !(c.kind === 'manual' && e.cams.some((x) => x.cam === c.cam)));
      const cam = { cam: c.cam, name: c.name, full: c.full, sd: c.sd };
      if (ev) ev.cams.push(cam);
      else events.push({ day: c.day, time: c.time, secs: c.secs, kind: c.kind, cams: [cam] });
    });
    events.forEach((e) => e.cams.sort((a, b) => camNum(a.cam) - camNum(b.cam)));
    return events.sort((a, b) => (a.day === b.day ? b.secs - a.secs : (a.day < b.day ? 1 : -1)));
  }

  function filterEvents(events, chip) {
    if (!chip || chip === 'all') return events.slice();
    const kinds = CHIPS[chip] || [chip];
    return events.filter((e) => kinds.includes(e.kind));
  }

  function parseClipParam(value) {
    const parts = String(value || '').split('/');
    if (parts.length !== 2) return null;
    const c = parseClipName(parts[0], parts[1]);
    return c ? { day: c.day, name: c.name } : null;
  }

  /** "Garden" if the panel knows the camera, else "Camera 93" (e.g. a removed one). */
  const camLabel = (cam, name) => String(name || '').trim() || cam.replace('cam_', 'Camera ');

  const clipUrl = (day, name) => `${BASE}/f/${day}/${name}`;
  const sdName = (name) => name.replace(/\.mp4$/, '_sd.mp4');
  const listUrl = (disk, day) => `${BASE}/${disk}/${day ? `${day}/` : ''}`;
  const kindLabel = (kind) => KIND_LABELS[kind] || kind;

  const api = {
    parseClipName, parseListing, mergeDays, buildIndex, filterEvents, parseClipParam,
    clipUrl, sdName, listUrl, kindLabel, camLabel, EVENT_GAP_SECS,
  };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.cctvClipsModel = api;
})(typeof window !== 'undefined' ? window : globalThis);
