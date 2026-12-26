/* CCTV Alarm Guard bar + per-camera schedule table + multi-channel alerts. */
(function () {
  const POLL_MS = 12000, STALE_MS = 45000;
  const METHODS = [
    { id: 'tts', label: 'OPi TTS' },
    { id: 'pushover', label: 'Pushover' },
    { id: 'telegram', label: 'Telegram' },
    { id: 'ntfy', label: 'ntfy' },
  ];
  let pollTimer = null, staleTimer = null, lastOkTs = 0, lastData = null;
  let formDirty = false;
  const $ = (id) => document.getElementById(id);

  function esc(str) {
    return String(str == null ? '' : str)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;')
      .replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }

  function setFeedback(msg, isError) {
    const el = $('ca-feedback');
    if (!el) return;
    el.textContent = msg || '';
    el.className = 'ca-feedback' + (isError ? ' ca-feedback--bad' : msg ? ' ca-feedback--ok' : '');
  }

  const PILL_SHORT = { armed: 'ARMED', sched: 'SCHED', off: 'OFF', error: 'ERR', stale: 'STALE', loading: '\u2026' }; // phones
  function setStatusPill(cls, text) {
    const pill = $('ca-status-pill');
    if (pill) {
      pill.className = 'ca-pill ca-pill--' + cls;
      pill.querySelector('.ca-short').textContent = PILL_SHORT[cls] || text;
      pill.querySelector('.ca-long').textContent = text;
      document.querySelector('#cctv-alarm-bar .ca-long-copy').textContent = text;
    }
  }

  function currentCameraOptions() {
    const list = [{ id: 'all', name: 'All Cameras' }];
    const rows = document.querySelectorAll('#ca-cam-list .ca-cam-row');
    if (rows.length) {
      rows.forEach((row) => {
        const inp = row.querySelector('.ca-cam-name');
        list.push({ id: row.dataset.camId, name: (inp && inp.value.trim()) || row.dataset.camId });
      });
      return list;
    }
    camsInOrder(lastData).forEach((c) => {
      list.push({ id: c.id, name: c.name || c.id });
    });
    return list;
  }

  // JSON object keys arrive sorted; camera_order is the order set in Settings → CCTV.
  function camsInOrder(data) {
    const cams = (data && data.cameras) || {};
    return ((data && data.camera_order) || Object.keys(cams)).map((id) => cams[id]).filter(Boolean);
  }

  function buildCamOptionsHtml(selected) {
    return currentCameraOptions().map((c) =>
      '<option value="' + esc(c.id) + '"' + (c.id === selected ? ' selected' : '') + '>' + esc(c.name) + '</option>'
    ).join('');
  }

  function syncScheduleCamLabels() {
    document.querySelectorAll('#ca-sched-rows .ca-sched-cam').forEach((sel) => {
      const prev = sel.value;
      sel.innerHTML = buildCamOptionsHtml(prev);
      sel.value = prev;
    });
  }

  function createScheduleRowEl(row, isAdmin) {
    const cam = (row && row.camera) || 'all';
    const start = (row && row.start) || '22:00';
    const end = (row && row.end) || '06:00';
    const methods = new Set(Array.isArray(row && row.methods) ? row.methods : ['tts']);
    const dis = isAdmin ? '' : ' disabled';

    const el = document.createElement('div');
    el.className = 'ca-sched-row';
    el.innerHTML =
      '<select class="ca-input ca-sched-cam" aria-label="Camera"' + dis + '>' +
        buildCamOptionsHtml(cam) +
      '</select>' +
      '<input type="time" class="ca-input ca-sched-start" aria-label="Start time" value="' + esc(start) + '"' + dis + ' />' +
      '<input type="time" class="ca-input ca-sched-end" aria-label="End time" value="' + esc(end) + '"' + dis + ' />' +
      '<div class="ca-method-group" role="group" aria-label="Alarm methods">' +
        METHODS.map((m) =>
          '<label class="ca-method-pill"><input type="checkbox" class="ca-sched-method" value="' + m.id + '"' +
          (methods.has(m.id) ? ' checked' : '') + dis + ' /><span>' + m.label + '</span></label>'
        ).join('') +
      '</div>' +
      '<button type="button" class="ca-icon-btn ca-icon-btn--del" onclick="removeCctvScheduleRow(this)" aria-label="Remove schedule" title="Remove row"' + dis + '>−</button>';
    return el;
  }

  function updateEmptyScheduleNotice() {
    const box = $('ca-sched-rows');
    if (!box) return;
    const hasRows = box.querySelectorAll('.ca-sched-row').length > 0;
    let empty = box.querySelector('.ca-sched-empty');
    if (!hasRows && !empty) {
      empty = document.createElement('div');
      empty.className = 'ca-empty ca-sched-empty';
      empty.textContent = 'No schedule rules yet. Tap + Add to arm a camera during specific hours.';
      box.appendChild(empty);
    } else if (hasRows && empty) {
      empty.remove();
    }
  }

  function addCctvScheduleRow(row) {
    const box = $('ca-sched-rows');
    if (!box) return;
    const isAdmin = !lastData || !!lastData.is_admin;
    box.appendChild(createScheduleRowEl(row || { camera: 'all', start: '22:00', end: '06:00', methods: ['tts'] }, isAdmin));
    updateEmptyScheduleNotice();
    formDirty = true;
  }

  function removeCctvScheduleRow(btn) {
    const row = btn && btn.closest('.ca-sched-row');
    if (row) {
      row.remove();
      updateEmptyScheduleNotice();
      formDirty = true;
    }
  }

  function isAdminUser(data) {
    if (data && typeof data.is_admin === 'boolean') return data.is_admin;
    if (lastData && typeof lastData.is_admin === 'boolean') return lastData.is_admin;
    return localStorage.getItem('userRole') === 'admin';
  }

  function syncAdminVisibility(isAdmin) {
    const controls = $('ca-admin-controls');
    const btn = $('ca-drawer-btn');
    const drawer = $('cctv-alarm-drawer');
    if (controls) {
      controls.classList.toggle('hidden', !isAdmin);
      controls.hidden = !isAdmin;
    }
    if (btn) {
      btn.classList.toggle('hidden', !isAdmin);
      btn.hidden = !isAdmin;
    }
    if (!isAdmin && drawer) {
      formDirty = false;
      drawer.classList.add('hidden');
      ['ca-sched-rows', 'ca-cam-list', 'ca-events-list', 'ca-channel-hints'].forEach((id) => {
        if ($(id)) $(id).innerHTML = '';
      });
    }
  }

  function renderBar(data) {
    syncAdminVisibility(!!data.is_admin);
    const mode = data.mode || 'disarmed';
    const armedIds = data.armed_cameras || [];
    const enabled = Object.values(data.cameras || {}).filter((c) => c.enabled && !c.away);
    if (data.armed_now) {
      if (mode === 'schedule') {
        const label = armedIds.length === 1 && data.cameras[armedIds[0]]
          ? 'ARMED (' + data.cameras[armedIds[0]].name + ')'
          : 'ARMED (' + armedIds.length + '/' + enabled.length + ' cams)';
        setStatusPill('armed', label);
      } else {
        setStatusPill('armed', 'ARMED');
      }
    } else if (mode === 'schedule') {
      const count = typeof data.schedule_count === 'number'
        ? data.schedule_count
        : (data.schedules || []).length;
      setStatusPill('sched', 'SCHED (' + count + (count === 1 ? ' rule)' : ' rules)'));
    } else {
      setStatusPill('off', 'DISARMED');
    }
    document.querySelectorAll('#cctv-alarm-bar .ca-seg-btn').forEach((btn) => {
      const active = btn.dataset.mode === mode;
      btn.classList.toggle('is-active', active);
      btn.setAttribute('aria-pressed', active ? 'true' : 'false');
    });
    const pageMode = $('ca-settings-mode');
    if (pageMode) pageMode.textContent = (document.querySelector('#ca-status-pill .ca-long') || {}).textContent || mode.toUpperCase();
    const live = enabled.filter((c) => c.state === 'connected').length;
    const locked = enabled.filter((c) => c.state === 'locked').length;
    if ($('ca-cam-summary')) {
      $('ca-cam-summary').textContent = !enabled.length ? '0 cams'
        : locked ? live + '/' + enabled.length + ' live (' + locked + ' lock)'
        : live + '/' + enabled.length + ' live';
    }
  }

  function renderForm(data) {
    const isAdmin = !!data.is_admin;
    if (!isAdmin) return;
    if (formDirty) return;
    const map = {
      'ca-filter-mode': data.filter_mode || 'human',
      'ca-cooldown': data.cooldown_sec || 30,
      'ca-tts-template': data.tts_template || '',
    };
    Object.entries(map).forEach(([id, v]) => { if ($(id)) $(id).value = v; });
    if ($('ca-bypass-mute')) $('ca-bypass-mute').checked = !!data.bypass_mute;

    const manualSet = new Set(Array.isArray(data.manual_methods) ? data.manual_methods : ['tts']);
    document.querySelectorAll('#cctv-alarm-drawer .ca-manual-method').forEach((cb) => {
      cb.checked = manualSet.has(cb.value);
      cb.disabled = !isAdmin;
    });

    const hints = $('ca-channel-hints');
    if (hints && data.channels) {
      const po = data.channels.pushover
        ? '<span class="ca-hint ca-hint--ok">● Pushover ready</span>'
        : '<span class="ca-hint ca-hint--warn">● Pushover: add keys in .env</span>';
      const tg = data.channels.telegram
        ? '<span class="ca-hint ca-hint--ok">● Telegram ready</span>'
        : '<span class="ca-hint ca-hint--warn">● Telegram: add TELEGRAM_BOT_TOKEN &amp; CCTV_TELEGRAM_CHAT_ID in .env</span>';
      const nt = data.channels.ntfy
        ? '<span class="ca-hint ca-hint--ok">● ntfy ready</span>'
        : '<span class="ca-hint ca-hint--warn">● ntfy: run scripts/ntfy_setup.sh</span>';
      hints.innerHTML = po + tg + nt;
    }

    const voiceSel = $('ca-tts-voice');
    if (voiceSel && Array.isArray(data.voices)) {
      voiceSel.innerHTML = ['<option value="">Dashboard Default Voice</option>']
        .concat(data.voices.map((v) => '<option value="' + esc(v.id) + '">' + esc(v.label) + '</option>'))
        .join('');
      voiceSel.value = data.tts_voice || '';
    }

    const camList = $('ca-cam-list');
    if (camList) {
      camList.innerHTML = camsInOrder(data).map((c) => {
        const cls = c.state === 'connected' ? 'ok'
          : (c.state === 'locked' || c.state === 'connecting') ? 'warn'
          : c.state === 'disabled' ? 'off' : 'bad';
        const armedBadge = c.armed_now
          ? '<span class="ca-cam-armed" title="Active methods: ' + esc((c.active_methods || []).join(', ')) + '">ARMED</span>'
          : '';
        const cf = c.filter_mode || 'default';
        const dis = isAdmin ? '' : ' disabled';
        return '<div class="ca-cam-row" data-cam-id="' + esc(c.id) + '">' +
          '<label class="ca-cam-toggle"><input type="checkbox" class="ca-cam-enabled"' +
          (c.enabled ? ' checked' : '') + dis + ' />' +
          '<span class="ca-cam-tag">' + esc(c.type.toUpperCase()) + '</span></label>' +
          '<input type="text" class="ca-input ca-cam-name" maxlength="40" value="' + esc(c.name) + '"' + dis + ' />' +
          '<select class="ca-input ca-cam-filter" aria-label="Trigger filter for ' + esc(c.name) + '"' + dis + '>' +
          '<option value="default"' + (cf === 'default' ? ' selected' : '') + '>Follow Global</option>' +
          '<option value="human"' + (cf === 'human' ? ' selected' : '') + '>Person Only</option>' +
          '<option value="all"' + (cf === 'all' ? ' selected' : '') + '>Person + Motion</option>' +
          '</select>' +
          '<div class="ca-cam-badges">' + armedBadge +
          '<span class="ca-cam-state ca-cam-state--' + cls + '" title="' + esc(c.message) + '">' +
          '<span class="ca-dot"></span>' + esc(c.away ? 'at 3D printer' : c.state) + '</span></div></div>';
      }).join('');
    }

    const schedBox = $('ca-sched-rows');
    if (schedBox) {
      schedBox.innerHTML = '';
      (data.schedules || []).forEach((row) => schedBox.appendChild(createScheduleRowEl(row, isAdmin)));
      updateEmptyScheduleNotice();
    }

    ['ca-filter-mode', 'ca-cooldown', 'ca-tts-voice', 'ca-tts-template', 'ca-bypass-mute',
      'ca-add-sched-btn', 'ca-save-btn', 'ca-test-tts-btn', 'ca-test-pushover-btn', 'ca-test-telegram-btn', 'ca-test-ntfy-btn'].forEach((id) => {
      if ($(id)) $(id).disabled = !isAdmin;
    });
  }

  function renderEvents(data) {
    if (!data || !data.is_admin) return;
    const list = $('ca-events-list');
    if (!list) return;
    const events = data.recent_events || [];
    if (!events.length) {
      list.innerHTML = '<div class="ca-empty">No camera detections yet since startup.</div>';
      return;
    }
    list.innerHTML = events.slice(0, 8).map((ev) => {
      const cls = ev.action === 'alarmed' ? 'bad' : ev.action === 'test' ? 'ok' : 'muted';
      const via = Array.isArray(ev.methods) && ev.methods.length ? ' [' + ev.methods.join('+') + ']' : '';
      return '<div class="ca-ev-row"><span class="ca-ev-time">' + esc(ev.time_str) + '</span>' +
        '<span class="ca-ev-cam">' + esc(ev.cam_name) + '</span>' +
        '<span class="ca-ev-kind">' + esc(ev.kind) + ' (' + esc(ev.raw_event) + ')</span>' +
        '<span class="ca-ev-act ca-ev-act--' + cls + '">' + esc(ev.action + via) + '</span></div>';
    }).join('');
  }

  async function apiJson(url, payload) {
    const opts = payload === undefined ? { credentials: 'same-origin' } : {
      method: 'POST', credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload),
    };
    const resp = await fetch(url, opts);
    const text = await resp.text();
    let json = {};
    try { json = JSON.parse(text); } catch (e) { throw new Error('HTTP ' + resp.status + ' (non-JSON response)'); }
    if (!resp.ok || json.status === 'error') throw new Error(json.message || 'HTTP ' + resp.status);
    return json;
  }

  async function fetchStatus() {
    if (document.hidden) return;
    if (!lastData) setStatusPill('loading', 'LOADING...');
    try {
      const data = await apiJson('/api/cctv_alarm/status');
      lastData = data; lastOkTs = Date.now();
      renderBar(data); renderForm(data); renderEvents(data);
    } catch (err) {
      setStatusPill('error', 'ALARM ERR');
      setFeedback('Status error: ' + err.message, true);
    }
  }

  function setMenuError(text) { if ($('ca-menu-error')) $('ca-menu-error').textContent = text; }

  // The gear menu on the CCTV bar closes on a tap outside it or Esc.
  function closeAlarmMenu(e) {
    const menu = $('cctv-alarm-bar');
    if (!menu || !menu.open) return;
    if (e.type === 'keydown' ? e.key !== 'Escape' : menu.contains(e.target)) return;
    menu.open = false;
    if (e.type === 'keydown') $('ca-status-pill').focus();
  }
  document.addEventListener('pointerdown', closeAlarmMenu);
  document.addEventListener('keydown', closeAlarmMenu);

  async function setCctvAlarmMode(mode) {
    if (!isAdminUser()) return;
    setFeedback('Updating mode...', false);
    try {
      const res = await apiJson('/api/cctv_alarm/arm', { mode });
      lastData = res.data; lastOkTs = Date.now();
      renderBar(res.data);
      if (!formDirty) renderForm(res.data);
      setFeedback('Mode set to ' + mode.toUpperCase() + '.', false);
      setMenuError('');
    } catch (err) {
      setFeedback('Failed: ' + err.message, true);
      setMenuError('Not changed: ' + err.message);
    }
  }

  async function saveCctvAlarmConfig() {
    const cameras = {};
    document.querySelectorAll('#ca-cam-list .ca-cam-row').forEach((row) => {
      const fSel = row.querySelector('.ca-cam-filter');
      cameras[row.dataset.camId] = {
        enabled: !!row.querySelector('.ca-cam-enabled').checked,
        name: (row.querySelector('.ca-cam-name').value || '').trim(),
        filter_mode: fSel ? fSel.value : 'default',
      };
    });
    const schedules = [];
    let emptyMethodRow = false;
    document.querySelectorAll('#ca-sched-rows .ca-sched-row').forEach((row) => {
      const methods = Array.from(row.querySelectorAll('.ca-sched-method:checked')).map((cb) => cb.value);
      if (!methods.length) emptyMethodRow = true;
      schedules.push({
        camera: row.querySelector('.ca-sched-cam').value,
        start: row.querySelector('.ca-sched-start').value || '22:00',
        end: row.querySelector('.ca-sched-end').value || '06:00',
        methods,
      });
    });
    if (emptyMethodRow) {
      setFeedback('Select at least one alarm method on every schedule row.', true);
      return;
    }
    const manual_methods = Array.from(document.querySelectorAll('#cctv-alarm-drawer .ca-manual-method:checked'))
      .map((cb) => cb.value);

    setFeedback('Saving...', false);
    try {
      const res = await apiJson('/api/cctv_alarm/config', {
        schedules,
        manual_methods,
        filter_mode: $('ca-filter-mode').value,
        cooldown_sec: parseInt($('ca-cooldown').value, 10) || 30,
        tts_voice: $('ca-tts-voice').value,
        tts_template: $('ca-tts-template').value,
        bypass_mute: $('ca-bypass-mute').checked,
        cameras,
      });
      formDirty = false; lastData = res.data; lastOkTs = Date.now();
      renderBar(res.data); renderForm(res.data); renderEvents(res.data);
      setFeedback('Alarm settings saved (' + schedules.length + ' schedule' + (schedules.length === 1 ? '' : 's') + ').', false);
    } catch (err) {
      setFeedback('Save failed: ' + err.message, true);
    }
  }

  async function testCctvAlarmChannel(method) {
    const label = method === 'telegram' ? 'Telegram' : method === 'ntfy' ? 'ntfy' : method === 'pushover' ? 'Pushover' : 'Pi speaker TTS';
    setFeedback('Sending ' + label + ' test...', false);
    try {
      const row = document.querySelector('#ca-cam-list .ca-cam-row');
      const res = await apiJson('/api/cctv_alarm/test', {
        cam_id: row ? row.dataset.camId : 'cam_49',
        method: method || 'tts',
        tts_voice: $('ca-tts-voice') ? $('ca-tts-voice').value : '',
        tts_template: $('ca-tts-template') ? $('ca-tts-template').value : '',
      });
      setFeedback(label + ' sent: "' + res.message + '"', false);
      setTimeout(fetchStatus, 600);
    } catch (err) {
      setFeedback(label + ' test failed: ' + err.message, true);
    }
  }

  // The alarm settings live in Settings → Camera alarm (#cctv-alarm-settings).
  // The CCTV "⚙ Alarm" button leaves the camera screen and opens that page.
  function openCctvAlarmSettings() {
    const cctv = $('cctv-tab');
    if ($('cctv-alarm-bar')) $('cctv-alarm-bar').open = false;
    if (cctv && !cctv.classList.contains('hidden') && typeof closeCctvModal === 'function') closeCctvModal();
    if (typeof showTab === 'function') showTab('cctv-alarm-settings');
  }
  function toggleCctvAlarmDrawer(force) { if (force !== false) openCctvAlarmSettings(); }

  // Load and refresh the settings page only while it is on screen.
  let pageTimer = null;
  function watchSettingsPage() {
    const page = $('cctv-alarm-settings');
    if (!page) return;
    let shown = false;
    const check = () => {
      const now = !page.classList.contains('hidden') && !page.classList.contains('sub-off');
      if (now && !shown) {
        syncAdminVisibility(isAdminUser());
        formDirty = false;
        fetchStatus();
        pageTimer = setInterval(fetchStatus, POLL_MS);
      } else if (!now && shown && pageTimer) {
        clearInterval(pageTimer); pageTimer = null;
      }
      shown = now;
    };
    new MutationObserver(check).observe(page, { attributes: true, attributeFilter: ['class'] });
    check();
  }

  function startCctvAlarmPolling() {
    stopCctvAlarmPolling();
    const roleIsAdmin = localStorage.getItem('userRole') === 'admin';
    if (lastData && !!lastData.is_admin !== roleIsAdmin) lastData = null;
    syncAdminVisibility(roleIsAdmin);
    fetchStatus();
    pollTimer = setInterval(fetchStatus, POLL_MS);
    staleTimer = setInterval(() => {
      if (lastOkTs && lastData && Date.now() - lastOkTs > STALE_MS) setStatusPill('stale', 'STALE');
    }, 5000);
  }

  function stopCctvAlarmPolling() {
    if (pollTimer) { clearInterval(pollTimer); pollTimer = null; }
    if (staleTimer) { clearInterval(staleTimer); staleTimer = null; }
  }

  document.addEventListener('DOMContentLoaded', () => {
    watchSettingsPage();
    const drawer = $('cctv-alarm-drawer');
    if (drawer) {
      drawer.addEventListener('input', (ev) => {
        formDirty = true;
        if (ev.target && ev.target.classList.contains('ca-cam-name')) syncScheduleCamLabels();
      });
      drawer.addEventListener('change', () => { formDirty = true; });
    }
  });

  Object.assign(window, {
    setCctvAlarmMode, saveCctvAlarmConfig, testCctvAlarmChannel,
    testCctvAlarmSpeaker: () => testCctvAlarmChannel('tts'),
    addCctvScheduleRow, removeCctvScheduleRow,
    toggleCctvAlarmDrawer, openCctvAlarmSettings, startCctvAlarmPolling, stopCctvAlarmPolling,
  });
})();
