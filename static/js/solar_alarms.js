// Inverter alarms on the Solar tab: active first, then history. Backend: /api/solar/alarms in solar_health.py.
(function () {
  'use strict';
  const REFRESH_MS = 60000;
  const $ = (id) => document.getElementById(id);
  let loaded = false;

  const visible = () => $('solar-tab') && !$('solar-tab').classList.contains('hidden') && !document.hidden;
  const parse = (s) => new Date(s.replace(' ', 'T'));
  const time = (d) => d.toLocaleTimeString(undefined, { hour: 'numeric', minute: '2-digit' });
  const stamp = (d) => `${d.toLocaleDateString(undefined, { day: 'numeric', month: 'short' })}, ${time(d)}`;

  function duration(from, to) {
    const min = Math.max(1, Math.round((to - from) / 60000));
    if (min < 120) return `${min} min`;
    return min < 2880 ? `${(min / 60).toFixed(1)} hours` : `${Math.round(min / 1440)} days`;
  }

  function item(a) {
    const li = document.createElement('li');
    li.dataset.level = a.ended ? 'past' : a.level;
    const start = parse(a.started);
    const lines = [a.ended
      ? `${stamp(start)} to ${start.toDateString() === parse(a.ended).toDateString() ? time(parse(a.ended)) : stamp(parse(a.ended))} (${duration(start, parse(a.ended))})`
      : `Since ${stamp(start)} (${duration(start, new Date())})`, a.ended ? '' : a.advice];
    const title = document.createElement('strong');
    title.textContent = a.title;
    li.append(title, ...lines.filter(Boolean).map((t) => {
      const s = document.createElement('span');
      s.textContent = t;
      return s;
    }));
    return li;
  }

  function render(data) {
    const active = data.alarms.filter((a) => !a.ended)
      .sort((a, b) => (a.level !== 'act') - (b.level !== 'act'));
    const past = data.alarms.filter((a) => a.ended);
    const state = $('sa-state');
    if (!data.available) {
      state.textContent = 'Unavailable: no direct connection to the inverter';
      state.dataset.level = 'warn';
    } else {
      state.textContent = active.length ? `${active.length} active` : 'No active alarms';
      state.dataset.level = active.some((a) => a.level === 'act') ? 'act' : active.length ? 'warn' : 'ok';
    }
    $('sa-active').replaceChildren(...active.map(item));
    $('sa-past').hidden = !past.length;
    $('sa-past-title').textContent = `Past alarms (${past.length})`;
    $('sa-history').replaceChildren(...past.map(item));
    $('sa-test').hidden = !data.can_test;
  }

  async function call(url, options) {
    const r = await fetch(url, options);
    const data = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(data.message || `Server error ${r.status}`);
    return data;
  }

  async function load() {
    try {
      render(await call('/api/solar/alarms'));
      loaded = true;
    } catch (e) {
      $('sa-state').textContent = loaded ? 'Could not refresh. Showing the last reading.' : `Alarms could not be loaded: ${e.message}`;
      $('sa-state').dataset.level = 'warn';
    }
  }

  async function test() {
    const out = $('sa-test-result');
    $('sa-test').disabled = true;
    out.textContent = 'Sending…';
    try {
      const { results } = await call('/api/solar/alarms/test', { method: 'POST' });
      const rows = Object.entries(results);
      out.textContent = rows.length ? rows.map(([name, info]) => `${name}: ${info}`).join('. ')
        : 'Inverter Alarms are switched off in the alert settings.';
    } catch (e) {
      out.textContent = `Test failed: ${e.message}`;
    } finally {
      $('sa-test').disabled = false;
    }
  }

  document.addEventListener('DOMContentLoaded', () => {
    if (!$('solar-alarms')) return;
    $('sa-test').onclick = test;
    new MutationObserver(() => { if (visible()) load(); }).observe($('solar-tab'), { attributes: true, attributeFilter: ['class'] });
    setInterval(() => { if (visible()) load(); }, REFRESH_MS);
    if (visible()) load();
  });
})();
