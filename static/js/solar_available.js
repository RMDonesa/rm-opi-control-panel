/* Solar available while the battery is full: wording (pure, node-tested) and rendering. */
(function (root) {
  'use strict';
  const LITTLE_SPARE_W = 300;
  const valid = (v) => typeof v === 'number' && Number.isFinite(v) && v >= 0;
  const kw = (w) => (w / 1000).toFixed(1);

  function text(available) {
    if (!available) return null;
    const { w, low, high, spare, basis } = available;
    if (![w, low, high, spare].every(valid)) return null;
    const free = spare < LITTLE_SPARE_W ? 'little spare' : `~${kw(spare)} kW spare`;
    const rough = basis === 'weather' ? ' · rough, from weather' : '';
    return { main: 'Limited: battery full', detail: `Could give ~${kw(w)} kW (${kw(low)}–${kw(high)}) · ${free}${rough}` };
  }

  function render(available) {
    const t = text(available);
    root.document.querySelectorAll('[data-solar-available]').forEach((el) => {
      el.hidden = !t;
      if (!t) {
        el.textContent = '';
        return;
      }
      const main = root.document.createElement('strong');
      main.textContent = t.main;
      const detail = root.document.createElement('span');
      detail.textContent = t.detail;
      el.textContent = '';
      el.append(main, ' ', detail);
    });
  }

  const api = { text, render };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.solarAvailable = api;
})(typeof window !== 'undefined' ? window : globalThis);
