/* CCTV Alarm Guard bar + settings drawer (mobile-first, dark mode). */
(function () {
  const POLL_MS = 8000, STALE_MS = 30000;
  let pollTimer = null, staleTimer = null, lastOkTs = 0, lastData = null;
  let drawerOpen = false, formDirty = false;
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

  function setStatusPill(cls, text) {
    const pill = $('ca-status-pill');
    if (pill) {
      pill.className = 'ca-pill ca-pill--' + cls;
      pill.innerHTML = '<span class="ca-dot"></span><span>' + esc(text) + '</span>';
    }
  }

  function renderBar(data) {
    const mode = data.mode || 'disarmed';
    if (data.armed_now) {
      setStatusPill('armed', mode === 'schedule' ? 'ARMED (' + data.schedule_start + '–' + data.schedule_end + ')' : 'ARMED');
    } else if (mode === 'schedule') {
      setStatusPill('sched', 'SCHED ' + data.schedule_start + '–' + data.schedule_end);
    } else {
      setStatusPill('off', 'DISARMED');
    }
    document.querySelectorAll('#cctv-alarm-bar .ca-seg-btn').forEach((btn) => {
      const active = btn.dataset.mode === mode;
      btn.classList.toggle('is-active', active);
      btn.setAttribute('aria-pressed', active ? 'true' : 'false');
    });
    const enabled = Object.values(data.cameras || {}).filter((c) => c.enabled);
    const live = enabled.filter((c) => c.state === 'connected').length;
    const locked = enabled.filter((c) => c.state === 'locked').length;
    if ($('ca-cam-summary')) {
      $('ca-cam-summary').textContent = !enabled.length ? '0 cams'
        : locked ? live + '/' + enabled.length + ' live (' + locked + ' lock)'
        : live + '/' + enabled.length + ' live';
    }
  }

  function renderForm(data) {
    if (formDirty) return;
    const isAdmin = !!data.is_admin;
    const map = {
      'ca-sched-start': data.schedule_start || '22:00',
      'ca-sched-end': data.schedule_end || '06:00',
      'ca-filter-mode': data.filter_mode || 'human',
      'ca-cooldown': data.cooldown_sec || 30,
      'ca-tts-template': data.tts_template || '',
    };
    Object.entries(map).forEach(([id, v]) => { if ($(id)) $(id).value = v; });
    if ($('ca-bypass-mute')) $('ca-bypass-mute').checked = !!data.bypass_mute;
    if ($('ca-pushover')) $('ca-pushover').checked = !!data.pushover_enabled;

    const voiceSel = $('ca-tts-voice');
    if (voiceSel && Array.isArray(data.voices)) {
      voiceSel.innerHTML = ['<option value="">Dashboard Default Voice</option>']
        .concat(data.voices.map((v) => '<option value="' + esc(v.id) + '">' + esc(v.label) + '</option>'))
        .join('');
      voiceSel.value = data.tts_voice || '';
    }

    const camList = $('ca-cam-list');
    if (camList) {
      camList.innerHTML = Object.values(data.cameras || {}).map((c) => {
        const cls = c.state === 'connected' ? 'ok'
          : (c.state === 'locked' || c.state === 'connecting') ? 'warn'
          : c.state === 'disabled' ? 'off' : 'bad';
        return '<div class="ca-cam-row" data-cam-id="' + esc(c.id) + '">' +
          '<label class="ca-cam-toggle"><input type="checkbox" class="ca-cam-enabled"' +
          (c.enabled ? ' checked' : '') + (isAdmin ? '' : ' disabled') + ' />' +
          '<span class="ca-cam-tag">' + esc(c.type.toUpperCase()) + '</span></label>' +
          '<input type="text" class="ca-input ca-cam-name" maxlength="40" value="' + esc(c.name) + '"' +
          (isAdmin ? '' : ' disabled') + ' />' +
          '<span class="ca-cam-state ca-cam-state--' + cls + '" title="' + esc(c.message) + '">' +
          '<span class="ca-dot"></span>' + esc(c.state) + '</span></div>';
      }).join('');
    }
    ['ca-sched-start', 'ca-sched-end', 'ca-filter-mode', 'ca-cooldown', 'ca-tts-voice',
      'ca-tts-template', 'ca-bypass-mute', 'ca-pushover', 'ca-save-btn', 'ca-test-btn'].forEach((id) => {
      if ($(id)) $(id).disabled = !isAdmin;
    });
  }

  function renderEvents(data) {
    const list = $('ca-events-list');
    if (!list) return;
    const events = data.recent_events || [];
    if (!events.length) {
      list.innerHTML = '<div class="ca-empty">No camera detections yet since startup.</div>';
      return;
    }
    list.innerHTML = events.slice(0, 8).map((ev) => {
      const cls = ev.action === 'alarmed' ? 'bad' : ev.action === 'test' ? 'ok' : 'muted';
      return '<div class="ca-ev-row"><span class="ca-ev-time">' + esc(ev.time_str) + '</span>' +
        '<span class="ca-ev-cam">' + esc(ev.cam_name) + '</span>' +
        '<span class="ca-ev-kind">' + esc(ev.kind) + ' (' + esc(ev.raw_event) + ')</span>' +
        '<span class="ca-ev-act ca-ev-act--' + cls + '">' + esc(ev.action) + '</span></div>';
    }).join('');
  }

  async function apiJson(url, payload) {
    const opts = payload === undefined ? { credentials: 'same-origin' } : {
      method: 'POST', credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload),
    };
    const resp = await fetch(url, opts);
    const json = await resp.json();
    if (!resp.ok || json.status === 'error') throw new Error(json.message || 'HTTP ' + resp.status);
    return json;
  }

  async function fetchStatus() {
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

  async function setCctvAlarmMode(mode) {
    setFeedback('Updating mode...', false);
    try {
      const res = await apiJson('/api/cctv_alarm/arm', { mode });
      lastData = res.data; lastOkTs = Date.now();
      renderBar(res.data);
      setFeedback('Mode set to ' + mode.toUpperCase() + '.', false);
    } catch (err) {
      setFeedback('Failed: ' + err.message, true);
    }
  }

  async function saveCctvAlarmConfig() {
    const cameras = {};
    document.querySelectorAll('#ca-cam-list .ca-cam-row').forEach((row) => {
      cameras[row.dataset.camId] = {
        enabled: !!row.querySelector('.ca-cam-enabled').checked,
        name: (row.querySelector('.ca-cam-name').value || '').trim(),
      };
    });
    setFeedback('Saving...', false);
    try {
      const res = await apiJson('/api/cctv_alarm/config', {
        schedule_start: $('ca-sched-start').value,
        schedule_end: $('ca-sched-end').value,
        filter_mode: $('ca-filter-mode').value,
        cooldown_sec: parseInt($('ca-cooldown').value, 10) || 30,
        tts_voice: $('ca-tts-voice').value,
        tts_template: $('ca-tts-template').value,
        bypass_mute: $('ca-bypass-mute').checked,
        pushover_enabled: $('ca-pushover').checked,
        cameras,
      });
      formDirty = false; lastData = res.data; lastOkTs = Date.now();
      renderBar(res.data); renderForm(res.data); renderEvents(res.data);
      setFeedback('Alarm settings saved.', false);
    } catch (err) {
      setFeedback('Save failed: ' + err.message, true);
    }
  }

  async function testCctvAlarmSpeaker() {
    setFeedback('Playing TTS test on Pi speaker...', false);
    try {
      const row = document.querySelector('#ca-cam-list .ca-cam-row');
      const res = await apiJson('/api/cctv_alarm/test', {
        cam_id: row ? row.dataset.camId : 'cam_49',
        tts_voice: $('ca-tts-voice') ? $('ca-tts-voice').value : '',
        tts_template: $('ca-tts-template') ? $('ca-tts-template').value : '',
      });
      setFeedback('Spoke: "' + res.message + '"', false);
      setTimeout(fetchStatus, 600);
    } catch (err) {
      setFeedback('Test failed: ' + err.message, true);
    }
  }

  function toggleCctvAlarmDrawer(force) {
    const drawer = $('cctv-alarm-drawer'), btn = $('ca-drawer-btn');
    if (!drawer) return;
    drawerOpen = typeof force === 'boolean' ? force : !drawerOpen;
    drawer.classList.toggle('hidden', !drawerOpen);
    if (btn) btn.setAttribute('aria-expanded', drawerOpen ? 'true' : 'false');
    if (drawerOpen) { formDirty = false; fetchStatus(); }
  }

  function startCctvAlarmPolling() {
    stopCctvAlarmPolling();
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
    const drawer = $('cctv-alarm-drawer');
    if (drawer) {
      drawer.addEventListener('input', () => { formDirty = true; });
      drawer.addEventListener('change', () => { formDirty = true; });
    }
  });

  Object.assign(window, {
    setCctvAlarmMode, saveCctvAlarmConfig, testCctvAlarmSpeaker,
    toggleCctvAlarmDrawer, startCctvAlarmPolling, stopCctvAlarmPolling,
  });
})();
