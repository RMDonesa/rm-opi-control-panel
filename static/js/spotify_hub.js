/* Spotify on the Nest Hub: Home play box + Settings card (controls: spotify_player.js).
   Server: /api/spotify/play, /api/spotify/settings (see spotify_hub.py). */
(function () {
  const $ = (id) => document.getElementById(id);

  function setStatus(text, kind) {
    const el = $('sp-status');
    if (!el) return;
    el.textContent = text;
    el.dataset.state = kind || '';
  }

  function setCommandsDisabled(disabled) {
    document.querySelectorAll('#sp-cmds .sp__cmd').forEach((b) => { b.disabled = disabled; });
  }

  function renderSpotifyCommands(commands) {
    const box = $('sp-cmds');
    if (!box) return;
    const list = Array.isArray(commands) ? commands.filter((c) => c && c.command) : [];
    box.innerHTML = '';
    box.hidden = list.length === 0;
    list.forEach((c) => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'sp__cmd';
      btn.title = `Play: ${c.command}`;
      btn.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.5v13l10.5-6.5z"/></svg>';
      const span = document.createElement('span');
      span.textContent = c.title || c.command;
      btn.appendChild(span);
      btn.addEventListener('click', () => spotifyPlay(c.command, c.title || c.command, true));
      box.appendChild(btn);
    });
  }

  async function loadSpotifyCommands() {
    if (!$('sp-cmds')) return;
    try {
      const r = await fetch('/api/spotify/commands', { signal: AbortSignal.timeout(10000) });
      if (!r.ok) return;
      const data = await r.json();
      if (data.ok) renderSpotifyCommands(data.commands || []);
    } catch (e) { /* keep existing buttons on transient error */ }
  }

  async function spotifyPlay(overrideQuery, overrideTitle, autoShuffle) {
    const input = $('sp-query'), btn = $('sp-play');
    if (!input || !btn || btn.disabled) return;
    if (typeof overrideQuery === 'string') input.value = overrideQuery;
    const query = (input.value || '').trim();
    if (!query) { setStatus('Type a song, artist or playlist first.', 'error'); input.focus(); return; }
    btn.disabled = true; input.disabled = true; setCommandsDisabled(true);
    setStatus('Turning on the speaker, then playing… (about 10 s)', 'busy');
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), 60000);
    try {
      const payload = { query };
      if (overrideTitle) payload.title = overrideTitle;
      if (autoShuffle) payload.shuffle = true;
      const r = await fetch('/api/spotify/play', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload), signal: ctrl.signal,
      });
      let data = {};
      try { data = await r.json(); } catch (e) { /* non-JSON reply */ }
      const notes = (data.notes || []).length ? ` · ${data.notes.join(' · ')}` : '';
      const shuf = data.shuffle ? (data.smart_shuffle ? ' · Smart Shuffle' : ' · Shuffle on') : '';
      if (r.ok && data.ok) {
        setStatus(`Now playing: ${data.now_playing}${shuf}${notes}`, 'ok');
        if (window.spPlayer) window.spPlayer.wake(data.now_playing, { shuffle: !!data.shuffle, smart_shuffle: !!data.smart_shuffle, source: data.source });
      }
      else setStatus((data.error || `Dashboard error (${r.status}).`) + notes, 'error');
    } catch (e) {
      setStatus(e.name === 'AbortError' ? 'No reply from the dashboard. Check the speaker and try again.'
                                        : 'Dashboard unreachable. Check your connection.', 'error');
    } finally {
      clearTimeout(timer);
      btn.disabled = false; input.disabled = false; setCommandsDisabled(false);
    }
  }

  function syncCmdsEmptyState() {
    const list = $('sp-cfg-cmds'), empty = $('sp-cfg-cmds-empty'), head = $('sp-cfg-cmds-head');
    if (!list) return;
    const hasRows = list.querySelectorAll('.sp-cfg-cmd-row').length > 0;
    if (empty) empty.hidden = hasRows;
    if (head) head.hidden = !hasRows;
  }

  function addSpotifyCommandRow(item, focusNew) {
    const list = $('sp-cfg-cmds');
    if (!list) return;
    const row = document.createElement('div');
    row.className = 'sp-cfg-cmd-row';

    const titleInput = document.createElement('input');
    titleInput.type = 'text';
    titleInput.maxLength = 40;
    titleInput.dataset.field = 'title';
    titleInput.placeholder = 'Button title (e.g. Morning Jazz)';
    titleInput.className = 'w-full bg-gray-800 p-2 rounded text-white border border-gray-600 text-sm';
    titleInput.value = (item && item.title) || '';

    const cmdInput = document.createElement('input');
    cmdInput.type = 'text';
    cmdInput.maxLength = 200;
    cmdInput.dataset.field = 'command';
    cmdInput.placeholder = 'Search words, Spotify or YouTube link';
    cmdInput.className = 'w-full bg-gray-800 p-2 rounded text-white border border-gray-600 text-sm';
    cmdInput.value = (item && item.command) || '';

    const delBtn = document.createElement('button');
    delBtn.type = 'button';
    delBtn.className = 'bg-gray-800 hover:bg-red-700 text-gray-300 hover:text-white border border-gray-600 rounded h-9 w-9 font-bold flex items-center justify-center';
    delBtn.setAttribute('aria-label', 'Remove command');
    delBtn.title = 'Remove command';
    delBtn.textContent = '−';
    delBtn.addEventListener('click', () => { row.remove(); syncCmdsEmptyState(); });

    row.append(titleInput, cmdInput, delBtn);
    list.appendChild(row);
    syncCmdsEmptyState();
    if (focusNew) titleInput.focus();
  }

  function renderSettingsCommands(commands) {
    const list = $('sp-cfg-cmds');
    if (!list) return;
    list.innerHTML = '';
    (commands || []).forEach((c) => addSpotifyCommandRow(c, false));
    syncCmdsEmptyState();
  }

  const isYouTube = (t) => /^(https?:\/\/)?([\w-]+\.)*(youtube\.com|youtu\.be)\//i.test((t || '').trim());

  // "After a YouTube video" choices: the fixed two plus every Spotify quick command.
  function renderAfterYouTube(commands, value) {
    const sel = $('sp-cfg-after');
    if (!sel) return;
    sel.innerHTML = '';
    [['resume', 'Continue my last Spotify music']]
      .concat((commands || []).filter((c) => !isYouTube(c.command))
        .map((c) => [c.command, `Play: ${c.title || c.command}`]))
      .concat([['off', 'Nothing (speaker turns off when idle)']])
      .forEach(([v, text]) => {
        const o = document.createElement('option');
        o.value = v; o.textContent = text; sel.appendChild(o);
      });
    sel.value = value || 'resume';
    if (sel.selectedIndex < 0) sel.value = 'resume';
  }

  function collectSpotifyCommands() {
    const list = $('sp-cfg-cmds');
    if (!list) return { ok: true, commands: [] };
    const commands = [];
    const rows = list.querySelectorAll('.sp-cfg-cmd-row');
    for (const row of rows) {
      const titleEl = row.querySelector('[data-field="title"]');
      const cmdEl = row.querySelector('[data-field="command"]');
      const title = (titleEl.value || '').trim();
      const command = (cmdEl.value || '').trim();
      if (!title && !command) continue;
      if (!command) {
        cmdEl.focus();
        return { ok: false, error: `Enter a search, Spotify link or YouTube link for "${title}".` };
      }
      commands.push({ title: title || command.slice(0, 40), command });
    }
    return { ok: true, commands };
  }

  async function loadSpotifySettings() {
    const sel = $('sp-cfg-switch');
    if (!sel) return;
    const msg = $('sp-cfg-msg');
    msg.textContent = 'Loading…';
    try {
      const r = await fetch('/api/spotify/settings');
      const data = await r.json();
      if (!r.ok) throw new Error(data.message || r.status);
      const s = data.settings;
      sel.innerHTML = '<option value="">-- No speaker switch --</option>';
      (data.switches || []).forEach((d) => {
        const o = document.createElement('option');
        o.value = `${d.id}|${d.dp}`;
        o.textContent = `${d.name} (Switch ${d.dp})`;
        sel.appendChild(o);
      });
      sel.value = s.tuya_device_id ? `${s.tuya_device_id}|${s.tuya_dp}` : '';
      $('sp-cfg-ip').value = s.hub_ip || '';
      $('sp-cfg-name').value = s.hub_name || '';
      $('sp-cfg-wait').value = s.bt_wait_s;
      $('sp-cfg-idle').value = s.idle_off_min;
      renderSettingsCommands(s.quick_commands || []);
      renderAfterYouTube(s.quick_commands, s.after_youtube);
      renderSpotifyCommands(s.quick_commands || []);
      $('sp-cfg-conn').textContent = data.connected ? 'Spotify: connected' : 'Spotify: not connected';
      $('sp-cfg-conn').dataset.state = data.connected ? 'ok' : 'error';
      $('sp-wake-conn').textContent = data.wake_connected ? '· connected' : '· not connected';
      $('sp-wake-conn').dataset.state = data.wake_connected ? 'ok' : 'error';
      msg.textContent = '';
    } catch (e) {
      msg.textContent = `Could not load Spotify settings (${e.message}).`;
    }
  }

  async function saveSpotifySettings() {
    const msg = $('sp-cfg-msg');
    const collected = collectSpotifyCommands();
    if (!collected.ok) { msg.textContent = collected.error; return; }
    const [id, dp] = ($('sp-cfg-switch').value || '|1').split('|');
    const body = {
      tuya_device_id: id, tuya_dp: Number(dp || 1), hub_ip: $('sp-cfg-ip').value,
      hub_name: $('sp-cfg-name').value, bt_wait_s: Number($('sp-cfg-wait').value || 8),
      idle_off_min: $('sp-cfg-idle').value === '' ? 30 : Number($('sp-cfg-idle').value),
      quick_commands: collected.commands, after_youtube: $('sp-cfg-after').value || 'resume',
    };
    msg.textContent = 'Saving…';
    try {
      const r = await fetch('/api/spotify/settings', {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body),
      });
      const data = await r.json();
      if (r.ok && data.settings) {
        renderSettingsCommands(data.settings.quick_commands || []);
        renderAfterYouTube(data.settings.quick_commands, data.settings.after_youtube);
        renderSpotifyCommands(data.settings.quick_commands || []);
      }
      msg.textContent = r.ok ? 'Saved.' : (data.message || `Error ${r.status}`);
    } catch (e) {
      msg.textContent = 'Save failed. Dashboard unreachable.';
    }
  }

  async function startSpotifyWake() {
    const msg = $('sp-wake-msg');
    const tab = window.open('', '_blank');  // open now so pop-up blockers allow it
    msg.textContent = 'Opening Spotify sign-in…';
    try {
      const r = await fetch('/api/spotify/wake_login');
      const data = await r.json();
      if (!r.ok) throw new Error(data.message || r.status);
      if (tab) tab.location = data.url; else window.location.href = data.url;
      msg.textContent = 'After signing in, copy the address of the page that does not load and paste it here.';
    } catch (e) {
      if (tab) tab.close();
      msg.textContent = `Could not start sign-in (${e.message}).`;
    }
  }

  async function finishSpotifyWake() {
    const msg = $('sp-wake-msg');
    const url = ($('sp-wake-url').value || '').trim();
    if (!url) { msg.textContent = 'Paste the 127.0.0.1 address first.'; return; }
    msg.textContent = 'Connecting…';
    try {
      const r = await fetch('/api/spotify/wake_connect', {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ url }),
      });
      const data = await r.json();
      msg.textContent = data.message || (r.ok ? 'Connected.' : `Error ${r.status}`);
      if (r.ok) { $('sp-wake-url').value = ''; loadSpotifySettings(); }
    } catch (e) {
      msg.textContent = 'Dashboard unreachable. Try again.';
    }
  }

  window.startSpotifyWake = startSpotifyWake;
  window.finishSpotifyWake = finishSpotifyWake;
  window.spotifyPlay = spotifyPlay;
  window.spSetStatus = setStatus;
  window.loadSpotifySettings = loadSpotifySettings;
  window.saveSpotifySettings = saveSpotifySettings;
  window.addSpotifyCommandRow = addSpotifyCommandRow;
  window.loadSpotifyCommands = loadSpotifyCommands;

  document.addEventListener('DOMContentLoaded', () => {
    const input = $('sp-query');
    if (input) input.addEventListener('keydown', (e) => { if (e.key === 'Enter') spotifyPlay(); });
    const tab = $('btn-tab-settings');
    if (tab) tab.addEventListener('click', loadSpotifySettings);
    if (window.location.hash === '#cctv-tab') {
      setTimeout(loadSpotifyCommands, 6000);
    } else {
      loadSpotifyCommands();
    }
  });
})();
