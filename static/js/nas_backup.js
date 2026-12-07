// OneDrive Backup Upload card on the NAS tab.
// Backend: /nas/onedrive_backup/{status,log,run} in app.py -> nas_backup_status.py.
// States: loading, OK, Running, Error, Overdue (no success in 8 days), NAS unreachable (grey),
// and stale (last good data kept when a refresh fails).
(function () {
  'use strict';
  const OVERDUE_MS = 8 * 86400000;
  const REFRESH_MS = 60000;
  const $ = (id) => document.getElementById(id);
  let lastData = null;
  let lastOkAt = null;

  function parseTime(v) {
    if (v === null || v === undefined || v === '') return null;
    const d = typeof v === 'number' ? new Date(v * 1000) : new Date(v);
    return isNaN(d) ? null : d;
  }

  function relTime(d) {
    const sec = Math.max(0, Math.round((Date.now() - d.getTime()) / 1000));
    const units = [['year', 31536000], ['month', 2592000], ['week', 604800], ['day', 86400], ['hour', 3600], ['minute', 60]];
    for (const [name, size] of units) {
      const n = Math.floor(sec / size);
      if (n >= 1) return `${n} ${name}${n > 1 ? 's' : ''} ago`;
    }
    return 'just now';
  }

  function setTime(el, value) {
    const d = parseTime(value);
    el.textContent = d ? relTime(d) : 'Never';
    el.title = d ? d.toLocaleString() : '';
    if (d) el.setAttribute('datetime', d.toISOString()); else el.removeAttribute('datetime');
  }

  function fmtBytes(n) {
    if (n === null || n === undefined) return '?';
    const u = ['B', 'KB', 'MB', 'GB', 'TB'];
    let i = 0;
    while (n >= 1024 && i < u.length - 1) { n /= 1024; i++; }
    return `${n.toFixed(i && n < 10 ? 1 : 0)} ${u[i]}`;
  }

  function badgeFor(data) {
    if (!data.reachable) return ['offline', 'NAS unreachable'];
    const st = data.status;
    if (st && st.state === 'running') return ['running', 'Running'];
    if (st && st.state === 'error') return ['error', 'Error'];
    const ok = parseTime(st && st.last_success);
    if (!ok || Date.now() - ok.getTime() > OVERDUE_MS) return ['overdue', 'Overdue'];
    return ['ok', 'OK'];
  }

  function el(tag, cls, text) {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text !== undefined) n.textContent = text;
    return n;
  }

  function renderSizes(sizes) {
    const box = $('od-sizes');
    box.replaceChildren();
    if (!sizes) return;
    box.append(el('p', 'od-sub', `${sizes.root} · ${fmtBytes(sizes.total)}`));
    const list = el('ul', 'od-list');
    sizes.folders.forEach((f) => {
      const li = el('li', 'od-row');
      li.append(el('span', '', `${f.name}/`), el('span', 'od-num', fmtBytes(f.size)));
      list.append(li);
      if (f.name === 'opi') {
        sizes.opi.forEach((c) => {
          const sub = el('li', 'od-row od-row--sub');
          const when = el('time');
          setTime(when, c.newest_epoch);
          sub.append(el('span', '', `${c.name}/ · ${c.count ?? 0} files · newest `), when,
                     el('span', 'od-num', fmtBytes(c.size)));
          list.append(sub);
        });
      }
    });
    box.append(list);
  }

  function renderPush(push) {
    const p = $('od-opi-push');
    p.replaceChildren();
    p.classList.remove('od-note--bad');
    if (!push) { p.textContent = 'Orange Pi push: has not run yet.'; return; }
    const when = el('time');
    setTime(when, push.last_run);
    if (push.state === 'error') {
      p.classList.add('od-note--bad');
      p.append(`Orange Pi push failed (`, when, `): ${push.message || 'unknown error'}`);
    } else {
      p.append('Orange Pi push OK, ', when);
    }
  }

  function render(data, stale) {
    const [kind, label] = badgeFor(data);
    const badge = $('od-badge');
    badge.className = `od-badge od-badge--${kind}`;
    badge.textContent = label;
    const st = data.status || {};
    setTime($('od-last-run'), st.last_run);
    setTime($('od-last-success'), st.last_success);
    const err = $('od-error');
    if (data.reachable && st.state === 'error') {
      err.textContent = `${st.message || 'Upload failed'} (exit code ${st.exit_code ?? '?'})`;
      err.classList.remove('hidden');
    } else {
      err.classList.add('hidden');
    }
    $('od-run-btn').disabled = !data.reachable || st.state === 'running';
    renderSizes(data.sizes);
    renderPush(data.opi_push);
    const upd = $('od-updated');
    upd.textContent = lastOkAt ? `${stale ? "Couldn't refresh. Showing data from " : 'Updated '}${lastOkAt.toLocaleTimeString()}` : '';
    upd.classList.toggle('od-note--bad', !!stale);
  }

  function loadOneDriveBackupCard() {
    if (!$('od-card')) return;
    fetch('/nas/onedrive_backup/status')
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(`HTTP ${r.status}`))))
      .then((data) => { lastData = data; lastOkAt = new Date(); render(data, false); })
      .catch(() => {
        if (lastData) { render(lastData, true); return; }
        const badge = $('od-badge');
        badge.className = 'od-badge od-badge--error';
        badge.textContent = "Couldn't load";
      });
  }

  function toggleOneDriveLog() {
    const pre = $('od-log');
    const btn = $('od-log-btn');
    if (!pre.classList.contains('hidden')) {
      pre.classList.add('hidden');
      btn.textContent = 'View log';
      btn.setAttribute('aria-expanded', 'false');
      return;
    }
    pre.textContent = 'Loading log…';
    pre.classList.remove('hidden');
    btn.textContent = 'Hide log';
    btn.setAttribute('aria-expanded', 'true');
    fetch('/nas/onedrive_backup/log')
      .then((r) => r.json())
      .then((d) => {
        pre.textContent = d.status === 'success' ? (d.log || '(log is empty)') : (d.message || 'Could not read log');
        pre.scrollTop = pre.scrollHeight;
      })
      .catch(() => { pre.textContent = 'Could not read log (network error).'; });
  }

  function runOneDriveUploadNow() {
    if (!confirm('Start the OneDrive upload on the NAS now?\n\nIt uploads /mnt/main_data/backups to OneDrive in the background.')) return;
    const btn = $('od-run-btn');
    btn.disabled = true;
    fetch('/nas/onedrive_backup/run', { method: 'POST' })
      .then((r) => r.json())
      .then((d) => {
        if (d.status !== 'success') { alert(`Could not start the upload: ${d.message}`); }
        setTimeout(loadOneDriveBackupCard, 4000);
      })
      .catch(() => { alert('Could not reach the dashboard server.'); btn.disabled = false; });
  }

  window.loadOneDriveBackupCard = loadOneDriveBackupCard;
  window.toggleOneDriveLog = toggleOneDriveLog;
  window.runOneDriveUploadNow = runOneDriveUploadNow;

  setInterval(() => {
    const tab = $('nas-tab');
    if (!document.hidden && tab && !tab.classList.contains('hidden')) loadOneDriveBackupCard();
  }, REFRESH_MS);
})();
