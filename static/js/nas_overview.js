// NAS tab: resources, main services and all containers. Backend: /nas/overview (nas_overview.py).
// States: loading, live, stale (last numbers kept, dimmed, with their time) and error.
(function () {
  'use strict';
  const REFRESH_MS = 10000;
  // [amber from, red from]
  const LIMITS = { cpu: [85, 95], cpuTemp: [80, 90], memory: [85, 95], storage: [80, 90], ssdTemp: [60, 70], hddTemp: [50, 60] };
  const POOLS = { cache_drive: { label: 'SSD', temp: 'ssdTemp' }, main_data: { label: 'HDD', temp: 'hddTemp', spins: true } };

  function level(kind, value) {
    if (value === null || value === undefined) return '';
    const [warn, bad] = LIMITS[kind];
    return value >= bad ? 'bad' : value >= warn ? 'warn' : 'ok';
  }

  function size(bytes) {
    if (bytes === null || bytes === undefined) return '?';
    const tb = bytes / 1e12;
    return tb >= 1 ? `${tb.toFixed(1)} TB` : `${Math.round(bytes / 1e9)} GB`;
  }

  function uptime(sec) {
    if (!sec) return '';
    const plural = (n, unit) => `${n} ${unit}${n === 1 ? '' : 's'}`;
    if (sec >= 86400) return `up ${plural(Math.floor(sec / 86400), 'day')}`;
    if (sec >= 3600) return `up ${plural(Math.floor(sec / 3600), 'hour')}`;
    return `up ${plural(Math.floor(sec / 60), 'minute')}`;
  }

  function serviceSummary(services) {
    const off = services.filter((s) => s.state === 'off');
    if (off.length) return { text: off.length <= 2 ? `${off.map((s) => s.name).join(' and ')} down` : `${off.length} down`, state: 'bad' };
    const unknown = services.filter((s) => s.state === 'unknown').length;
    if (unknown) return { text: `${unknown} not checked`, state: 'warn' };
    return { text: 'All main OK', state: 'ok' };
  }

  function containerSummary(list) {
    if (!list) return 'No answer from Docker';
    const n = (state) => list.filter((c) => c.state === state).length;
    const warn = n('warn');
    return `${warn ? `${warn} need${warn === 1 ? 's' : ''} attention · ` : ''}${n('on')} on · ${n('off')} off`;
  }

  const model = { level, size, uptime, serviceSummary, containerSummary };
  if (typeof module !== 'undefined' && module.exports) { module.exports = model; return; }

  const $ = (id) => document.getElementById(id);
  let lastOkAt = null;
  let busy = false;

  function el(tag, cls, text) {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text !== undefined) n.textContent = text;
    return n;
  }

  function setVal(id, value, unit, state) {
    const n = $(id);
    n.textContent = value === null || value === undefined ? '--' : `${value}${unit}`;
    n.dataset.level = state || '';
  }

  function meter(label, percent, state) {
    const bar = el('span', 'nas-meter');
    bar.dataset.level = state;
    bar.setAttribute('role', 'img');
    bar.setAttribute('aria-label', percent === null ? `${label} use not known` : `${label} ${percent}% full`);
    const fill = el('span');
    fill.style.width = `${percent || 0}%`;
    bar.append(fill);
    return bar;
  }

  function renderStorage(pools) {
    $('nas-storage').replaceChildren(...pools.map((p) => {
      const conf = POOLS[p.name] || { label: p.name, temp: 'hddTemp' };
      const row = el('li', 'nas-disk');
      const pct = el('b', 'nas-num', p.percent === null ? '--' : `${p.percent}%`);
      pct.dataset.level = level('storage', p.percent);
      const free = p.size !== null && p.used !== null ? `${size(p.size - p.used)} free` : '';
      const info = el('span', 'nas-disk__info', free);
      if (p.temp !== null) {
        const t = el('span', 'nas-num', `${p.temp}°C`);
        t.dataset.level = level(conf.temp, p.temp);
        info.append(' · ', t);
      }
      if (conf.spins) {
        const spin = el('span', '', window.nasHddSpin || '');
        spin.id = 'nas-hdd-spin';
        info.append(' ', spin);
      }
      if (p.health !== 'ONLINE') {
        const bad = el('b', 'nas-num', ` ${p.health}`);
        bad.dataset.level = 'bad';
        info.append(bad);
      }
      row.append(el('span', 'nas-disk__name', conf.label), meter(conf.label, p.percent, level('storage', p.percent)), pct, info);
      return row;
    }));
  }

  function renderServices(services) {
    $('nas-services').replaceChildren(...services.map((s) => {
      const li = el('li');
      const item = el(s.url ? 'a' : 'span', 'nas-svc');
      item.dataset.state = s.state;
      item.append(el('span', 'nas-dot'), el('span', '', s.name));
      if (s.state !== 'on') item.append(el('span', 'nas-svc__state', s.state === 'off' ? 'Down' : 'Not checked'));
      else item.append(el('span', 'sr-only', 'online'));
      if (s.url) {
        item.href = s.url;
        if (s.url.startsWith('http')) { item.target = '_blank'; item.rel = 'noopener'; }
        item.addEventListener('click', (e) => {
          if (s.state === 'off') { e.preventDefault(); alert(`${s.name} is offline and cannot be opened.`); }
          else if (s.url === '#cctv-tab') { e.preventDefault(); window.showTab('cctv-tab'); }
        });
      }
      li.append(item);
      return li;
    }));
    const sum = serviceSummary(services);
    $('nas-services-sum').textContent = sum.text;
    $('nas-services-sum').dataset.level = sum.state;
  }

  function renderContainers(list) {
    $('nas-ct-sum').textContent = containerSummary(list);
    $('nas-containers').replaceChildren(...(list || []).map((c) => {
      const li = el('li', 'nas-ct');
      li.dataset.state = c.state;
      li.append(el('span', 'nas-dot'), el('span', 'nas-ct__name', c.name), el('span', 'nas-ct__detail', c.detail));
      return li;
    }));
  }

  function render(data) {
    renderServices(data.services);
    if (!data.reachable) { showStale(); return; }
    const r = data.resources;
    setVal('nas-cpu', r.cpu, '%', level('cpu', r.cpu));
    setVal('nas-cpu-temp', r.cpu_temp, '°C', level('cpuTemp', r.cpu_temp));
    const mem = r.memory;
    setVal('nas-mem', mem && mem.percent, '%', level('memory', mem && mem.percent));
    $('nas-mem-sub').textContent = mem ? `${Math.round(mem.used / 2 ** 30)} GB used` : '';
    setVal('nas-fan', r.fan_rpm, '');
    $('nas-uptime').textContent = uptime(r.uptime);
    renderStorage(r.storage);
    renderContainers(data.containers);
    lastOkAt = new Date();
    $('nas-res').dataset.state = 'live';
    $('nas-note').textContent = '';
  }

  function showStale() {
    $('nas-res').dataset.state = lastOkAt ? 'stale' : 'error';
    $('nas-uptime').textContent = '';
    $('nas-note').textContent = lastOkAt
      ? `The NAS is not answering. Numbers are from ${lastOkAt.toLocaleTimeString()}.`
      : 'The NAS is not answering, so there are no numbers to show.';
    $('nas-ct-sum').textContent = lastOkAt ? `Old list, ${lastOkAt.toLocaleTimeString()}` : 'Not available';
  }

  function loadNasOverview() {
    const tab = $('nas-tab');
    if (busy || document.hidden || !tab || tab.classList.contains('hidden')) return;
    busy = true;
    fetch('/nas/overview')
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(`HTTP ${r.status}`))))
      .then(render)
      .catch(() => {
        showStale();
        $('nas-note').textContent = `Couldn't load NAS details.${lastOkAt ? ` Showing ${lastOkAt.toLocaleTimeString()}.` : ''} Trying again.`;
        document.querySelectorAll('.nas-svc').forEach((n) => { n.dataset.state = 'unknown'; });
        $('nas-services-sum').textContent = 'Not checked';
        $('nas-services-sum').dataset.level = 'warn';
      })
      .finally(() => { busy = false; });
  }

  window.loadNasOverview = loadNasOverview;
  setInterval(loadNasOverview, REFRESH_MS);
})();
