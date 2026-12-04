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

  async function spotifyPlay() {
    const input = $('sp-query'), btn = $('sp-play');
    const query = (input.value || '').trim();
    if (!query) { setStatus('Type a song, artist or playlist first.', 'error'); input.focus(); return; }
    btn.disabled = true; input.disabled = true;
    setStatus('Turning on the speaker, then playing… (about 10 s)', 'busy');
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), 45000);
    try {
      const r = await fetch('/api/spotify/play', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query }), signal: ctrl.signal,
      });
      let data = {};
      try { data = await r.json(); } catch (e) { /* non-JSON reply */ }
      const notes = (data.notes || []).length ? ` · ${data.notes.join(' · ')}` : '';
      if (r.ok && data.ok) { setStatus(`Now playing: ${data.now_playing}${notes}`, 'ok'); if (window.spPlayer) window.spPlayer.wake(data.now_playing); }
      else setStatus((data.error || `Dashboard error (${r.status}).`) + notes, 'error');
    } catch (e) {
      setStatus(e.name === 'AbortError' ? 'No reply from the dashboard. Check the speaker and try again.'
                                        : 'Dashboard unreachable. Check your connection.', 'error');
    } finally {
      clearTimeout(timer);
      btn.disabled = false; input.disabled = false;
    }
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
    const [id, dp] = ($('sp-cfg-switch').value || '|1').split('|');
    const body = {
      tuya_device_id: id, tuya_dp: Number(dp || 1), hub_ip: $('sp-cfg-ip').value,
      hub_name: $('sp-cfg-name').value, bt_wait_s: Number($('sp-cfg-wait').value || 8),
        idle_off_min: $('sp-cfg-idle').value === '' ? 30 : Number($('sp-cfg-idle').value),
    };
    msg.textContent = 'Saving…';
    try {
      const r = await fetch('/api/spotify/settings', {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body),
      });
      const data = await r.json();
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

  document.addEventListener('DOMContentLoaded', () => {
    const input = $('sp-query');
    if (input) input.addEventListener('keydown', (e) => { if (e.key === 'Enter') spotifyPlay(); });
    const tab = $('btn-tab-settings');
    if (tab) tab.addEventListener('click', loadSpotifySettings);
  });
})();
