// Renders the plain-English solar & battery load advisor note under #powerline.
// Pure formatting helper is exported for Node unit tests when module.exports exists.
(function (root) {
  'use strict';

  function formatMeta(advice) {
    if (!advice || !advice.ready) return '';
    if (advice.off_grid) return 'Backup power';
    if (advice.daytime) {
      if (advice.fluctuating) return 'Shifting clouds';
      if (advice.fading) return 'Sun fading';
      if (advice.battery_full && advice.level !== 'good') return 'Battery full';
      return advice.level === 'good' ? 'Good sun' : (advice.level === 'caution' ? 'Charging first' : 'Low sun');
    }
    if (/electric grid/i.test(advice.headline || '')) {
      return 'On grid';
    }
    if (typeof advice.night_excess_w === 'number') {
      if (advice.night_excess_w >= 350) return 'Good till 6 AM';
      if (advice.night_excess_w >= 0) return 'Tight till 6 AM';
      return 'Short of 6 AM';
    }
    return 'Rough guide';
  }

  function formatFootnote(advice) {
    if (advice && advice.ready && !advice.daytime) {
      return 'Rough guide only — changes as ACs turn on or off. Aims to keep backup battery safe until 6 AM.';
    }
    return 'Rough guide only — changes with clouds and what\'s turned on. Accounts for sun dropping around 3–5 PM and battery charging.';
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

  function renderForecast(forecast) {
    var el = document.getElementById('pa-forecast');
    if (!el) return;
    el.textContent = '';
    el.hidden = !(forecast && forecast.text);
    if (el.hidden) return;
    el.dataset.state = forecast.state || 'live';
    var label = document.createElement('b');
    label.textContent = 'Forecast: ';
    el.appendChild(label);
    el.appendChild(document.createTextNode(forecast.text));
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

    renderForecast(advice && advice.ready ? advice.forecast : null);

    if (!advice || !advice.ready) {
      box.dataset.state = 'loading';
      box.dataset.level = 'loading';
      if (titleEl) titleEl.textContent = (advice && advice.headline) || 'Checking solar & battery…';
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

    if (titleEl) titleEl.textContent = advice.headline || 'Power guide';
    if (metaEl) metaEl.textContent = isStale ? 'Waiting for update' : formatMeta(advice);
    if (detailEl) {
      detailEl.textContent = isStale
        ? 'No fresh update from the inverter yet — numbers may be old.'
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
      renderForecast(null);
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
