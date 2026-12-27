/* Solar graph day navigator: browse historical 5-min power & thermal graphs back to oldest sample.
 * Used by loadSolarGraph() in scripts.js and "View graph" buttons in solar_ledger.js. */
(function (root) {
  'use strict';
  const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  const $ = (id) => (typeof document !== 'undefined' ? document.getElementById(id) : null);

  function localToday(now) {
    const d = now || new Date();
    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
  }

  function shiftDay(iso, delta) {
    const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(iso || ''));
    if (!m) return null;
    const d = new Date(Number(m[1]), Number(m[2]) - 1, Number(m[3]) + delta);
    return localToday(d);
  }

  function formatDay(iso) {
    const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(iso || ''));
    if (!m) return String(iso || '');
    const name = MONTHS[Number(m[2]) - 1];
    return name ? `${name} ${Number(m[3])}, ${m[1]}` : iso;
  }

  let selectedDate = null; // null = Live 24h rolling window
  let loadedDate = null;
  let minDate = null;

  function syncControls() {
    const today = localToday();
    const input = $('sg-date');
    const prev = $('sg-prev');
    const next = $('sg-next');
    const live = $('sg-live');
    if (input) {
      input.max = today;
      if (minDate) input.min = minDate;
      input.value = selectedDate || today;
    }
    if (prev) prev.disabled = Boolean(minDate && selectedDate && selectedDate <= minDate);
    if (next) next.disabled = selectedDate === null;
    if (live) live.setAttribute('aria-pressed', String(selectedDate === null));
  }

  function setStatus(text, level) {
    const el = $('sg-status');
    if (!el) return;
    el.textContent = text;
    el.dataset.level = level || '';
  }

  function selectDate(iso, scroll) {
    const today = localToday();
    selectedDate = iso && /^\d{4}-\d{2}-\d{2}$/.test(iso) && iso <= today ? iso : null;
    loadedDate = null;
    syncControls();
    setStatus(selectedDate ? `Loading ${formatDay(selectedDate)}…` : 'Loading last 24 hours…', '');
    if (scroll) {
      const target = $('solar-graph-nav');
      if (target && typeof target.scrollIntoView === 'function') {
        const lite = document.documentElement.classList.contains('lite');
        target.scrollIntoView({ behavior: lite ? 'auto' : 'smooth', block: 'start' });
      }
    }
    if (typeof root.loadSolarGraph === 'function') root.loadSolarGraph(true);
  }

  const nav = {
    localToday,
    shiftDay,
    formatDay,
    getDate: () => selectedDate,
    getUrl: () => (selectedDate ? `/solar/graph_data?date=${encodeURIComponent(selectedDate)}` : '/solar/graph_data'),
    shouldSkipAuto: () => Boolean(selectedDate && selectedDate < localToday() && loadedDate === selectedDate),
    onLoaded(count, oldest) {
      if (oldest && /^\d{4}-\d{2}-\d{2}$/.test(oldest)) minDate = oldest;
      loadedDate = selectedDate;
      syncControls();
      setStatus(selectedDate ? `${formatDay(selectedDate)} · ${count} readings` : `Last 24 hours · ${count} readings`, 'ok');
    },
    onEmpty(oldest) {
      if (oldest && /^\d{4}-\d{2}-\d{2}$/.test(oldest)) minDate = oldest;
      loadedDate = selectedDate;
      syncControls();
      const note = selectedDate
        ? `No 5-min readings for ${formatDay(selectedDate)}${minDate && selectedDate < minDate ? ` (5-min data starts ${formatDay(minDate)})` : ''}.`
        : 'Waiting for readings…';
      setStatus(note, 'warn');
    },
    onError(msg) {
      setStatus(`Could not load graph: ${msg || 'request failed'}`, 'warn');
    },
    openDate(iso) {
      selectDate(iso, true);
    },
  };

  if (typeof document !== 'undefined') {
    document.addEventListener('DOMContentLoaded', () => {
      if (!$('solar-graph-nav')) return;
      syncControls();
      $('sg-prev').onclick = () => {
        const base = selectedDate || localToday();
        const prev = shiftDay(base, -1);
        if (prev && (!minDate || prev >= minDate)) selectDate(prev, false);
      };
      $('sg-next').onclick = () => {
        if (!selectedDate) return;
        const today = localToday();
        const nxt = shiftDay(selectedDate, 1);
        selectDate(nxt && nxt <= today ? nxt : null, false);
      };
      $('sg-live').onclick = () => selectDate(null, false);
      $('sg-date').onchange = (ev) => selectDate(ev.target.value || null, false);
    });
  }

  if (typeof module !== 'undefined' && module.exports) module.exports = nav;
  else root.solarGraphNav = nav;
})(typeof window !== 'undefined' ? window : globalThis);
