// MikroTik tab: router numbers, scripts and backups. Backend: §6 of app.py, mikrotik_overview.py.
// States: loading, live, stale (last numbers kept, dimmed, with their time) and error.
(function () {
  'use strict';
  const REFRESH_MS = 60000; // each read is a login in the router's log
  const NAMES = { home: 'Home', redtop: 'Redtop' };
  const LIMITS = { cpu: [85, 95], memory: [85, 95], storage: [85, 95], temp: [75, 90] }; // [amber from, red from]

  function level(kind, value) {
    if (value === null || value === undefined) return '';
    const [warn, bad] = LIMITS[kind];
    return value >= bad ? 'bad' : value >= warn ? 'warn' : 'ok';
  }

  // RouterOS writes uptime as 1w5d3h2m1s.
  function uptime(text) {
    const n = (unit) => Number((String(text || '').match(new RegExp(`(\\d+)${unit}(?![a-z])`)) || [])[1] || 0);
    const plural = (v, unit) => `up ${v} ${unit}${v === 1 ? '' : 's'}`;
    const days = n('w') * 7 + n('d');
    if (days) return plural(days, 'day');
    if (n('h')) return plural(n('h'), 'hour');
    return text ? plural(n('m'), 'minute') : '';
  }

  function size(bytes) {
    if (bytes >= 2 ** 30) return `${(bytes / 2 ** 30).toFixed(1)} GB`;
    return `${Math.round(bytes / 2 ** 20)} MB`;
  }

  function speed(bits) {
    if (bits === null || bits === undefined) return '--';
    if (bits >= 1e6) return `${(bits / 1e6).toFixed(1)} Mbps`;
    return `${Math.round(bits / 1e3)} kbps`;
  }

  // The folder can hold other files that change daily, so only real router backups count as "latest".
  function latestBackup(files) {
    return files.filter((f) => /\.(backup|rsc)$/i.test(f.name)).sort((a, b) => b.timestamp - a.timestamp)[0] || null;
  }

  const model = { level, uptime, size, speed, latestBackup };
  if (typeof module !== 'undefined' && module.exports) { module.exports = model; return; }

  const $ = (id) => document.getElementById(id);
  const last = {};    // router -> { data, at }: last good numbers
  const busy = {};    // router -> a read is running
  let target = 'home';
  let scriptsState = ''; // '', 'loading', 'ok' or 'error', for the router on screen

  function el(tag, cls, text) {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text !== undefined) n.textContent = text;
    return n;
  }

  function button(text, onclick) {
    const b = el('button', 'btn', text);
    b.type = 'button';
    b.addEventListener('click', onclick);
    return b;
  }

  function getJson(url, options) {
    return fetch(url, options).then((r) => r.json());
  }

  // ---------- Numbers ----------
  function setVal(id, value, unit, state) {
    $(id).textContent = value === null || value === undefined ? '--' : `${value}${unit}`;
    $(id).dataset.level = state || '';
  }

  function renderPorts(ports) {
    $('mt-ports').replaceChildren(...(ports || []).map((p) => {
      const li = el('li', 'nas-ct');
      li.dataset.state = p.up ? 'on' : 'off';
      const name = el('span', 'nas-ct__name', p.name);
      if (p.comment) name.append(el('small', '', ` ${p.comment}`));
      li.append(el('span', 'nas-dot'), name, el('span', 'nas-ct__detail', p.up ? `↓ ${speed(p.rx)}  ↑ ${speed(p.tx)}` : 'No link'));
      return li;
    }));
    if (!ports) $('mt-ports').append(el('li', 'nas-help', 'The router did not list its ports.'));
  }

  function renderNumbers(d) {
    const { memory: mem, storage } = d || {};
    setVal('mt-cpu', d && d.cpu_load, '%', level('cpu', d && d.cpu_load));
    setVal('mt-mem', mem && mem.percent, '%', level('memory', mem && mem.percent));
    $('mt-mem-sub').textContent = mem ? `${size(mem.free)} free` : '';
    setVal('mt-temp', d && d.temperature, '°C', level('temp', d && d.temperature));
    setVal('mt-online', d && d.hotspot_active, '');
    $('mt-model').textContent = (d && d.model) || '--';
    $('mt-version').textContent = (d && d.version) || '--';
    setVal('mt-storage', storage && size(storage.free), ' free', level('storage', storage && storage.percent));
    setVal('mt-dhcp', d && d.dhcp_bound, '');
    setVal('mt-users', d && d.users, '');
    if (d) renderPorts(d.ports); else $('mt-ports').replaceChildren();
    const up = d && d.ports ? `${d.ports.filter((p) => p.up).length} of ${d.ports.length} ports linked` : '';
    $('mt-details-peek').textContent = up;
  }

  function setState(state) {
    $('mt-res').dataset.state = state;
    const [dot, text] = { live: ['on', 'Online'], loading: ['busy', 'Checking…'], stale: ['bad', 'Not answering'], error: ['bad', 'Not answering'], unknown: ['busy', 'Not checked'] }[state];
    $('mt-dot').dataset.state = dot;
    $('mt-state').textContent = text;
    if (state === 'unknown') $('mt-res').dataset.state = 'stale';
    $('mt-uptime').textContent = state === 'live' ? uptime(last[target].data.uptime) : '';
  }

  // `routerDown`: the router did not answer. Otherwise the dashboard itself could not be reached.
  function showFailed(routerDown) {
    const old = last[target];
    renderNumbers(old && old.data);
    setState(!routerDown ? 'unknown' : old ? 'stale' : 'error');
    $('mt-note').textContent = (routerDown ? `The ${NAMES[target]} router is not answering.` : 'Couldn\'t reach the dashboard.')
      + (old ? ` Numbers are from ${old.at.toLocaleTimeString()}.` : ' There are no numbers to show.')
      + ' Trying again every minute.';
  }

  function loadInfo() {
    const router = target; // a late answer must never land under the other router
    if (busy[router]) return;
    busy[router] = true;
    getJson(`/mikrotik_info?target=${router}`)
      .then((d) => {
        if (d.status === 'success') last[router] = { data: d, at: new Date() };
        if (router !== target) return;
        if (d.status !== 'success') { showFailed(true); return; }
        renderNumbers(d);
        setState('live');
        $('mt-note').textContent = '';
        if (scriptsState === 'error') loadScripts();
      })
      .catch(() => { if (router === target) showFailed(false); })
      .finally(() => { busy[router] = false; });
  }

  // ---------- Scripts ----------
  function scriptButtons(box, scripts, router, emptyText) {
    if (!scripts.length) { box.replaceChildren(el('p', 'nas-help', emptyText)); return; }
    box.replaceChildren(...scripts.map((s) => button(s.name, (e) => runScript(s.name, router, e.currentTarget))));
  }

  function showScriptsMessage(text, retry) {
    $('priority-scripts').replaceChildren(el('p', 'nas-help', text));
    if (retry) $('priority-scripts').append(button('Try again', loadScripts));
    $('other-scripts').replaceChildren(el('p', 'nas-help', text));
    $('mt-other-peek').textContent = '';
  }

  function loadScripts() {
    const router = target;
    scriptsState = 'loading';
    showScriptsMessage('Loading scripts…');
    getJson(`/mikrotik_scripts?target=${router}`)
      .then((d) => {
        if (router !== target) return;
        if (d.status !== 'success') throw new Error(d.message);
        scriptsState = 'ok';
        const other = d.other_scripts || [];
        scriptButtons($('priority-scripts'), d.priority_scripts || [], router, 'None yet. Give a script the comment Script_1, Script_2 and so on to show it here.');
        scriptButtons($('other-scripts'), other, router, 'No other scripts.');
        $('mt-other-peek').textContent = String(other.length);
      })
      .catch(() => {
        if (router !== target) return;
        scriptsState = 'error';
        showScriptsMessage(`Couldn't load the ${NAMES[router]} scripts.`, true);
      });
  }

  function runScript(name, router, btn) {
    if (!window.confirm(`Run "${name}" on the ${NAMES[router]} router now?`)) return;
    btn.textContent = 'Running…';
    btn.disabled = true;
    getJson('/mikrotik_run_script', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name, target: router }),
    })
      .then((d) => alert(d.status === 'success' ? `✅ ${d.message}` : `❌ ${d.message}`))
      .catch(() => alert(`❌ No answer. "${name}" may or may not have run on ${NAMES[router]}.`))
      .finally(() => { btn.textContent = name; btn.disabled = false; });
  }

  // ---------- Backups ----------
  // The file goes to the router chosen at the top; the label follows it.
  function uploadButton(file) {
    const b = button(`To ${NAMES[target]} router`, () => window.openUploadModal(file, target, NAMES[target]));
    b.dataset.upload = '';
    return b;
  }

  function loadBackups() {
    const list = $('backup-list');
    const peek = $('mt-backup-peek');
    getJson('/mikrotik_backups')
      .then((d) => {
        if (d.status !== 'success') throw new Error(d.message);
        const latest = latestBackup(d.files);
        peek.textContent = latest ? `Latest: ${new Date(latest.timestamp * 1000).toLocaleDateString([], { month: 'short', day: 'numeric' })}` : `${d.files.length} files`;
        if (!d.files.length) { list.replaceChildren(el('li', 'nas-help', 'No backup files found.')); return; }
        list.replaceChildren(...d.files.map((f) => {
          const li = el('li', 'mt-file');
          const name = el('span', 'mt-file__name', f.name);
          name.append(el('small', '', `${f.date} · ${f.size}`));
          const get = el('a', 'btn', 'Download');
          get.href = `/download_backup/${encodeURIComponent(f.name)}`;
          li.append(name, get, uploadButton(f.name));
          return li;
        }));
      })
      .catch(() => {
        peek.textContent = 'Not available';
        const li = el('li', 'nas-help', 'Couldn\'t load the backup list. ');
        li.append(button('Try again', loadBackups));
        list.replaceChildren(li);
      });
  }

  // ---------- Tab ----------
  function selectRouter(router) {
    target = router;
    document.querySelectorAll('#mt-routers button').forEach((b) => {
      const on = String(b.dataset.router === router);
      if (b.getAttribute('aria-pressed') !== on) b.setAttribute('aria-pressed', on); // motion.js flashes on every write
    });
    document.querySelectorAll('#backup-list [data-upload]').forEach((b) => { b.textContent = `To ${NAMES[router]} router`; });
    $('mt-note').textContent = '';
    renderNumbers(last[router] && last[router].data);
    setState('loading');
    loadInfo();
    loadScripts();
  }

  window.loadMikrotikTab = () => { selectRouter(target); loadBackups(); };
  document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('#mt-routers button').forEach((b) => b.addEventListener('click', () => { if (b.dataset.router !== target) selectRouter(b.dataset.router); }));
  });
  setInterval(() => {
    const tab = $('mikrotik-tab');
    if (tab && !document.hidden && !tab.classList.contains('hidden')) loadInfo();
  }, REFRESH_MS);
})();
