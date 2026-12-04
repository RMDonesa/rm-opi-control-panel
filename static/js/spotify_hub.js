/* Spotify on the Nest Hub: Home play box + Settings card.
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
      if (r.ok && data.ok) setStatus(`Now playing: ${data.now_playing}${notes}`, 'ok');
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
      $('sp-cfg-conn').textContent = data.connected ? 'Spotify: connected' : 'Spotify: not connected';
      $('sp-cfg-conn').dataset.state = data.connected ? 'ok' : 'error';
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

  window.spotifyPlay = spotifyPlay;
  window.loadSpotifySettings = loadSpotifySettings;
  window.saveSpotifySettings = saveSpotifySettings;

  document.addEventListener('DOMContentLoaded', () => {
    const input = $('sp-query');
    if (input) input.addEventListener('keydown', (e) => { if (e.key === 'Enter') spotifyPlay(); });
    const tab = $('btn-tab-settings');
    if (tab) tab.addEventListener('click', loadSpotifySettings);
  });
})();
