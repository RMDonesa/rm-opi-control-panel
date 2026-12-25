// Solar health card on the Solar tab: status, categories, MPPT balance, trends, cleaning log.
// Backend: /api/solar/* in solar_health.py. Keeps the last good data on screen if a refresh fails.
(function () {
  'use strict';
  const REFRESH_MS = 60000;
  const LEVEL = { 'Optimal': 'ok', 'Cleaning Suggested': 'clean', 'Check String / Hardware': 'act' };
  const WORD = { ok: 'OK', watch: 'Watch', act: 'Action', learning: 'Learning' };
  const $ = (id) => document.getElementById(id);
  const charts = {};
  let range = '30d';
  let trend = null;
  let loaded = false;

  const visible = () => $('solar-tab') && !$('solar-tab').classList.contains('hidden') && !document.hidden;
  const css = (name) => getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  const fmtDate = (d) => new Date(`${d}T00:00`).toLocaleDateString(undefined, { day: 'numeric', month: 'short', year: 'numeric' });

  async function api(url, options) {
    const r = await fetch(url, options);
    const data = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(data.message || `Server error ${r.status}`);
    return data;
  }

  function el(tag, text, cls) {
    const n = document.createElement(tag);
    if (text !== undefined) n.textContent = text;
    if (cls) n.className = cls;
    return n;
  }

  function sourceLine(source) {
    if (!source || !source.source) return ['No live reading yet', 'warn'];
    const age = source.age_s < 90 ? 'just now' : `${Math.round(source.age_s / 60)} min ago`;
    const name = source.source === 'local' ? 'Inverter on your network' : 'GoodWe cloud (inverter not answering locally)';
    return [`${name}, ${age}`, source.age_s > 900 || source.source !== 'local' ? 'warn' : 'ok'];
  }

  function renderHealth(h) {
    const [text, level] = sourceLine(h.source);
    $('sh-source').textContent = text;
    $('sh-source').dataset.level = level;
    $('sh-pct').textContent = h.cleanliness_pct === null ? '–' : `${Math.round(h.cleanliness_pct)}%`;
    $('sh-badge').textContent = h.badge;
    $('sh-badge').dataset.level = LEVEL[h.badge] || 'learning';
    $('sh-advice').textContent = h.importing ? 'Importing past data. This takes a few minutes.' : h.advice;
    $('sh-cats').replaceChildren(...h.categories.map((c) => {
      const box = el('div', undefined, 'sh__cat');
      const dt = el('dt', c.title);
      dt.dataset.level = c.status;
      dt.append(el('span', WORD[c.status]));
      box.append(dt, el('dd', c.detail));
      return box;
    }));

    $('sh-balance').hidden = h.mppt1_share === null;
    if (h.mppt1_share !== null) {
      const one = Math.round(h.mppt1_share * 100);
      $('sh-m1').textContent = `MPPT1 ${one}%`;
      $('sh-m2').textContent = `MPPT2 ${100 - one}%`;
      $('sh-bar').style.width = `${one}%`;
      $('sh-usual').style.left = `${h.mppt1_usual * 100}%`;
      $('sh-usual-text').textContent = `The line marks your usual balance, ${Math.round(h.mppt1_usual * 100)}% on MPPT1.`;
    }

    const base = h.baseline;
    const notes = [];
    if (base.progress !== null && base.progress < 5) notes.push(`Recalibrating after cleaning: ${base.progress} of 5 clear days.`);
    else if (base.kind === 'provisional') notes.push('100% is your best clear days so far. Log a cleaning to set it from freshly cleaned panels.');
    if (h.tomorrow_kwh) notes.push(`Tomorrow the panels could make about ${Math.round(h.tomorrow_kwh)} kWh.`);
    $('sh-base').textContent = notes.join(' ');
    $('sh-open').hidden = !h.can_log;
  }

  function renderLog(events, canLog) {
    $('sh-log').replaceChildren(...events.slice().reverse().map((e) => {
      const li = el('li');
      const gain = e.gain_pct === null
        ? (e.clear_days_after < 5 ? `Measuring: ${e.clear_days_after} of 5 clear days` : 'Not enough clear days before it to compare')
        : `Output ${e.gain_pct >= 0 ? 'up' : 'down'} ${Math.abs(e.gain_pct)}% after cleaning`;
      li.append(el('strong', fmtDate(e.date)), el('span', gain));
      if (e.notes) li.append(el('span', e.notes));
      if (canLog) {
        const b = el('button', 'Delete');
        b.type = 'button';
        b.setAttribute('aria-label', `Delete cleaning on ${fmtDate(e.date)}`);
        b.onclick = () => remove(e, b);
        li.append(b);
      }
      return li;
    }));
  }

  function draw(id, datasets, unit, y) {
    if (charts[id]) charts[id].destroy();
    const ink = css('--ink-2');
    charts[id] = new window.Chart($(id).getContext('2d'), {
      type: 'line',
      data: { labels: trend.days.map((d) => d.date), datasets },
      options: {
        responsive: true, maintainAspectRatio: false, animation: false,
        interaction: { mode: 'index', intersect: false },
        plugins: {
          legend: { display: false },
          tooltip: {
            callbacks: {
              title: (items) => fmtDate(items[0].label),
              label: (c) => `${c.dataset.label}: ${c.parsed.y} ${unit}`,
              afterBody: (items) => {
                const d = trend.days[items[0].dataIndex];
                return [d.throttled_min >= 30 ? `Battery full, panels held back: ${Math.round(d.throttled_min / 6) / 10} h` : '',
                  d.rain_mm ? `Rain: ${d.rain_mm} mm` : '', trend.cleanings.includes(d.date) ? 'Panels cleaned' : ''].filter(Boolean);
              },
            },
          },
        },
        scales: {
          x: { grid: { display: false }, ticks: { color: ink, maxTicksLimit: 6, maxRotation: 0, callback(v) {
            return new Date(`${this.getLabelForValue(v)}T00:00`).toLocaleDateString(undefined, { day: 'numeric', month: 'short' });
          } } },
          y: { ...y, grid: { color: css('--rule') }, ticks: { color: ink, maxTicksLimit: 5, callback: (v) => `${v} ${unit}` } },
        },
      },
    });
  }

  function lastClearText(days) {
    const last = days.map((d) => d.index_pct !== null).lastIndexOf(true);
    if (last < 0) return 'No clear-sky reading in this period.';
    const since = last < days.length - 1 ? ' Later days had too little steady sun while the battery was charging.' : '';
    return `Last clear-sky reading: ${fmtDate(days[last].date)}.${since}`;
  }

  function renderTrend() {
    if (!trend || !trend.days.length) {
      $('sh-trend-note').textContent = 'No daily history yet.';
      return;
    }
    const base = { tension: 0, borderWidth: 2, pointRadius: 0, pointHitRadius: 12 };
    const line = css('--line-power');
    const cleaned = (d) => trend.cleanings.includes(d.date);
    draw('sh-kwh', [
      { ...base, label: 'Actual', data: trend.days.map((d) => d.kwh), borderColor: line, backgroundColor: line },
      { ...base, label: 'Expected for the weather', data: trend.days.map((d) => d.expected_kwh), borderColor: css('--ink-3'), backgroundColor: css('--ink-3'), borderDash: [5, 4] },
    ], 'kWh', { beginAtZero: true });
    draw('sh-index', [
      { ...base, label: 'Clear-sky output', data: trend.days.map((d) => d.index_pct), spanGaps: true, borderColor: line, backgroundColor: line,
        pointRadius: trend.days.map((d) => (cleaned(d) ? 6 : d.index_pct === null ? 0 : 2.5)) },
      { ...base, label: 'Cleaning level', data: trend.days.map(() => 90), borderColor: css('--bad'), backgroundColor: css('--bad'), borderWidth: 1, borderDash: [5, 4] },
    ], '%', { suggestedMin: 75, suggestedMax: 105 });
    $('sh-last-clear').textContent = lastClearText(trend.days);
    $('sh-trend-note').textContent = 'Actual falls below expected on days the battery was full, because the system does not export. Only clear-sky moments with the battery still charging count toward cleanliness.';
  }

  async function loadTrend() {
    const wanted = range;
    try {
      const [data] = await Promise.all([api(`/api/solar/trend?range=${wanted}`),
        window.Chart ? null : window.ensureChartJs()]);
      if (wanted !== range) return;
      trend = data;
      renderTrend();
    } catch (e) {
      $('sh-trend-note').textContent = `The trend could not be loaded: ${e.message}`;
    }
  }

  async function loadHealth() {
    const card = $('solar-health');
    try {
      const [h, events] = await Promise.all([api('/api/solar/health'), api('/api/solar/cleanings')]);
      renderHealth(h);
      renderLog(events, h.can_log);
      card.dataset.state = 'ready';
      loaded = true;
    } catch (e) {
      if (!loaded) card.dataset.state = 'error';
      $('sh-source').textContent = loaded ? 'Could not refresh. Showing the last reading.' : `Solar health could not be loaded: ${e.message}`;
      $('sh-source').dataset.level = 'warn';
    }
  }

  async function open() {
    await loadHealth();
    if (loaded) loadTrend();
  }

  async function save(ev) {
    ev.preventDefault();
    const btn = $('sh-save');
    btn.disabled = true;
    $('sh-error').textContent = '';
    try {
      await api('/api/solar/cleanings', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ date: $('sh-date').value, notes: $('sh-notes').value }),
      });
      $('sh-form').reset();
      toggleForm(false);
      await open();
    } catch (e) {
      $('sh-error').textContent = e.message;
    } finally {
      btn.disabled = false;
    }
  }

  async function remove(event, btn) {
    if (!window.confirm(`Delete the cleaning on ${fmtDate(event.date)}? This also changes the clean-panel baseline.`)) return;
    btn.disabled = true;
    try {
      await api(`/api/solar/cleanings/${event.id}`, { method: 'DELETE' });
      await open();
    } catch (e) {
      btn.disabled = false;
      window.alert(`Not deleted: ${e.message}`);
    }
  }

  function toggleForm(show) {
    const now = new Date();
    const today = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}-${String(now.getDate()).padStart(2, '0')}`;
    $('sh-form').hidden = !show;
    $('sh-open').setAttribute('aria-expanded', String(show));
    $('sh-date').max = today;
    if (show) { $('sh-date').value = today; $('sh-date').focus(); }
  }

  document.addEventListener('DOMContentLoaded', () => {
    if (!$('solar-health')) return;
    $('sh-open').onclick = () => toggleForm($('sh-form').hidden);
    $('sh-form').onsubmit = save;
    document.querySelectorAll('.sh__ranges button').forEach((b) => {
      b.onclick = () => {
        range = b.dataset.range;
        document.querySelectorAll('.sh__ranges button').forEach((o) => o.setAttribute('aria-pressed', String(o === b)));
        loadTrend();
      };
    });
    new MutationObserver(() => { if (visible()) open(); }).observe($('solar-tab'), { attributes: true, attributeFilter: ['class'] });
    new MutationObserver(() => { if (trend && visible()) renderTrend(); }).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
    setInterval(() => { if (visible()) loadHealth(); }, REFRESH_MS);
    if (visible()) open();
  });
})();
