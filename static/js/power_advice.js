// Renders the plain-English solar & battery load advisor note under #powerline.
// Pure formatting helper is exported for Node unit tests when module.exports exists.
(function (root) {
  'use strict';

  function fmtWatts(w) {
    var v = Math.abs(Math.round(w / 10) * 10);
    return v >= 1000 ? (v / 1000).toFixed(1) + ' kW' : v + ' W';
  }

  function formatMeta(advice) {
    if (!advice || !advice.ready) return '';
    if (advice.off_grid) return 'Off-grid est.';
    if (advice.daytime) {
      var kwh = typeof advice.remaining_kwh === 'number' ? advice.remaining_kwh.toFixed(1) : '–';
      return '~' + kwh + ' kWh solar left';
    }
    if (typeof advice.night_excess_w === 'number') {
      return '~' + fmtWatts(advice.night_excess_w) + (advice.night_excess_w >= 0 ? ' spare → 6 AM' : ' over → 6 AM');
    }
    return 'Estimate';
  }

  function formatFootnote(advice) {
    if (advice && advice.ready && !advice.daytime) {
      return 'Night estimate — shifts as ACs cycle. Budget targets 21% reserve at 6:00 AM (+extra load on top of current house draw).';
    }
    var src = (advice && advice.history_days > 0)
      ? (advice.history_days + '-day solar history (incl. 3–5 PM decline)')
      : 'clear-sky solar curve (incl. 3–5 PM decline)';
    return 'Estimate only — shifts with live solar and load. Uses ' + src + ', battery charging needs, and 21% reserve.';
  }

  function makeChip(load) {
    var el = document.createElement('span');
    el.className = 'pa__chip';
    el.dataset.status = load.status || 'caution';
    el.textContent = load.label || '';
    if (load.impact) el.title = load.impact;
    return el;
  }

  function makeRow(load) {
    var li = document.createElement('li');
    li.className = 'pa__row';
    li.dataset.status = load.status || 'caution';

    var left = document.createElement('div');
    left.className = 'pa__app';

    var title = document.createElement('b');
    title.textContent = (load.label || '') + ' ';
    var range = document.createElement('span');
    range.textContent = load.range || '';
    title.appendChild(range);
    left.appendChild(title);

    if (load.note) {
      var sub = document.createElement('small');
      sub.textContent = load.note;
      left.appendChild(sub);
    }

    var right = document.createElement('span');
    right.className = 'pa__impact';
    right.textContent = load.impact || '';

    li.appendChild(left);
    li.appendChild(right);
    return li;
  }

  var lastAdvice = null;

  function renderPowerAdvice(advice) {
    var box = document.getElementById('power-advisor');
    if (!box) return;
    lastAdvice = advice || null;

    var titleEl = document.getElementById('pa-title');
    var metaEl = document.getElementById('pa-meta');
    var detailEl = document.getElementById('pa-detail');
    var chipsEl = document.getElementById('pa-chips');
    var listEl = document.getElementById('pa-list');
    var footEl = document.getElementById('pa-foot');
    var moreEl = document.getElementById('pa-more');

    if (!advice || !advice.ready) {
      box.dataset.state = 'loading';
      box.dataset.level = 'loading';
      if (titleEl) titleEl.textContent = (advice && advice.headline) || 'Calculating power estimate…';
      if (metaEl) metaEl.textContent = '';
      if (detailEl) detailEl.textContent = '';
      if (chipsEl) { chipsEl.innerHTML = ''; chipsEl.hidden = true; }
      if (moreEl) moreEl.hidden = true;
      return;
    }

    var line = document.getElementById('powerline');
    var isStale = line && line.dataset.state === 'stale';
    box.dataset.state = isStale ? 'stale' : 'live';
    box.dataset.level = advice.level || 'caution';

    if (titleEl) titleEl.textContent = advice.headline || 'Power estimate';
    if (metaEl) metaEl.textContent = isStale ? 'Paused (stale reading)' : formatMeta(advice);
    if (detailEl) {
      detailEl.textContent = isStale
        ? 'Waiting for a fresh inverter reading — last estimate may be out of date.'
        : (advice.detail || '');
    }

    var loads = Array.isArray(advice.loads) ? advice.loads : [];
    if (chipsEl) {
      chipsEl.innerHTML = '';
      loads.forEach(function (l) { chipsEl.appendChild(makeChip(l)); });
      chipsEl.hidden = loads.length === 0;
    }
    if (listEl) {
      listEl.innerHTML = '';
      loads.forEach(function (l) { listEl.appendChild(makeRow(l)); });
    }
    if (footEl) footEl.textContent = formatFootnote(advice);
    if (moreEl) moreEl.hidden = loads.length === 0;
  }

  function setPowerAdviceState(state) {
    var box = document.getElementById('power-advisor');
    if (!box) return;
    if (state === 'error') {
      box.dataset.state = 'error';
      box.dataset.level = 'loading';
      var titleEl = document.getElementById('pa-title');
      var metaEl = document.getElementById('pa-meta');
      var detailEl = document.getElementById('pa-detail');
      if (titleEl) titleEl.textContent = 'Power estimate unavailable';
      if (metaEl) metaEl.textContent = 'Connection error';
      if (detailEl) detailEl.textContent = 'Could not reach the dashboard for the latest solar read.';
      return;
    }
    if (lastAdvice) renderPowerAdvice(lastAdvice);
  }

  function bindStaleObserver() {
    var line = document.getElementById('powerline');
    if (!line || typeof MutationObserver === 'undefined') return;
    new MutationObserver(function () {
      if (lastAdvice) renderPowerAdvice(lastAdvice);
    }).observe(line, { attributes: true, attributeFilter: ['data-state'] });
  }

  if (typeof document !== 'undefined') {
    document.addEventListener('DOMContentLoaded', bindStaleObserver);
  }
  if (root) {
    root.renderPowerAdvice = renderPowerAdvice;
    root.setPowerAdviceState = setPowerAdviceState;
  }
  if (typeof module !== 'undefined' && module.exports) {
    module.exports = { formatMeta: formatMeta, formatFootnote: formatFootnote };
  }
})(typeof window !== 'undefined' ? window : null);
