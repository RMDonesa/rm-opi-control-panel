/* Settings → CCTV → Cameras (admin): order, add and remove. Server: cctv_cameras_admin.py. */
(function () {
  'use strict';
  const URL = '/api/cctv_cameras';
  const TYPE_NAMES = { icsee: 'iCSee', tapo: 'Tapo' };

  async function send(path, method, body) {
    const res = await fetch(URL + path, {
      method, headers: { 'Content-Type': 'application/json' }, body: body ? JSON.stringify(body) : undefined,
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.message || `Error ${res.status}`);
    return data;
  }

  // Same name as on the CCTV tab: the nickname from the overlay map wins
  const shownName = (cam) => ((window.activeCctvTuyaMaps || {})[cam.id] || {}).nickname || cam.name;

  function button(text, label, onClick, cls) {
    const b = document.createElement('button');
    b.type = 'button';
    b.className = `ca-btn ${cls || ''}`;
    b.textContent = text;
    b.setAttribute('aria-label', label);
    b.addEventListener('click', onClick);
    return b;
  }

  function init() {
    const card = document.getElementById('cctv-cameras');
    const page = document.getElementById('settings-tab');
    if (!card || !page) return;
    const list = card.querySelector('.cam-list');
    const form = card.querySelector('form');
    const status = card.querySelector('.ca-feedback');
    const hint = card.querySelector('[data-type-hint]');
    let cams = [];
    const tapo = card.querySelector('.tapo-use');
    let use = '';
    let busy = false;

    const take = (data) => { cams = data.all; use = data.tapo_use; };

    const say = (text, bad) => {
      status.textContent = text;
      status.className = 'ca-feedback' + (bad ? ' ca-feedback--bad' : text ? ' ca-feedback--ok' : '');
    };

    function paint() {
      list.replaceChildren(...cams.map((cam, i) => {
        const row = document.createElement('li');
        row.className = 'cam-list__row';
        const text = document.createElement('div');
        text.className = 'cam-list__text';
        const name = document.createElement('strong');
        name.textContent = shownName(cam);
        const info = document.createElement('span');
        info.textContent = `${TYPE_NAMES[cam.type] || cam.type} · ${cam.ip}${cam.away ? ' · at the 3D printer' : ''}${cam.remote ? ' · at another place' : ''}`;
        text.append(name, info);
        const up = button('↑', `Move ${shownName(cam)} up`, () => move(i, -1));
        const down = button('↓', `Move ${shownName(cam)} down`, () => move(i, 1));
        up.disabled = busy || i === 0;
        down.disabled = busy || i === cams.length - 1;
        row.append(text, up, down);
        if (cam.added) {
          const del = button('Remove', `Remove ${shownName(cam)}`, () => remove(cam), 'cam-list__del');
          del.disabled = busy;
          row.append(del);
        }
        return row;
      }));
      form.querySelector('[type="submit"]').disabled = busy;
      tapo.hidden = !use;
      tapo.querySelectorAll('[data-tapo-use]').forEach((b) => {
        b.setAttribute('aria-pressed', String(b.dataset.tapoUse === use));
        b.disabled = busy;
      });
      tapo.querySelector('[data-tapo-note]').textContent = use === 'printer'
        ? 'It is hidden from CCTV. Its person alarm and its earthquake and fire recording are off.'
        : 'Its live view and new timelapses are off in the Printers tab.';
    }

    /** One change at a time; the server's answer is what we show. */
    async function change(message, work) {
      if (busy) return false;
      busy = true;
      paint();
      say(message);
      let ok = false;
      try {
        const data = await work();
        take(data);
        window.cctvViews.setCams(data.cams);
        say(data.message);
        ok = true;
      } catch (err) {
        say(`Not saved: ${err.message}`, true);
      }
      busy = false;
      paint();
      return ok;
    }

    async function move(i, step) {
      const order = cams.map((c) => c.id);
      [order[i], order[i + step]] = [order[i + step], order[i]];
      await change('Saving…', () => send('/order', 'POST', { order }));
      const row = list.children[i + step];
      const same = row && row.querySelectorAll('button')[step < 0 ? 0 : 1];
      if (same) (same.disabled ? row.querySelector('button:not(:disabled)') : same).focus();
    }

    function remove(cam) {
      if (!confirm(`Remove ${shownName(cam)} from the panel?\n\nIts live view and person alarm stop. Clips already saved are kept. Cameras pause for a few seconds.`)) return;
      change('Removing…', () => send(`/${cam.id}`, 'DELETE'));
    }

    tapo.addEventListener('click', async (e) => {
      const b = e.target.closest('[data-tapo-use]');
      if (!b || b.dataset.tapoUse === use) return;
      const next = b.dataset.tapoUse;
      if (next === 'printer' && !confirm('Use the Tapo at the 3D printer?\n\nIts person alarm and its earthquake and fire recording stop until you switch it back to CCTV.')) return;
      await change('Switching…', () => send('/tapo', 'POST', { use: next }));
      b.focus();
    });

    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      const body = { ...Object.fromEntries(new FormData(form)), remote: form.elements.remote.checked };
      if (await change('Checking the camera and adding it. This can take a minute…', () => send('', 'POST', body))) {
        form.reset();
        paintHint();
      }
    });
    const paintHint = () => {
      hint.textContent = form.elements.type.value === 'tapo'
        ? 'Use the Camera Account from the Tapo app (camera → Advanced settings), not your Tapo email. Talk is not set up for added Tapo cameras.'
        : 'Use the device login from the iCSee app.';
    };
    form.elements.type.addEventListener('change', paintHint);
    paintHint();

    async function load() {
      say('Loading…');
      try {
        const res = await fetch(URL);
        const data = await res.json();
        if (!res.ok) throw new Error(data.message || `Error ${res.status}`);
        take(data);
        paint();
        say('');
      } catch (err) {
        say(`Could not load: ${err.message}. Reopen this page to retry.`, true);
      }
    }

    let shown = false;
    const check = () => {
      const now = !page.classList.contains('hidden') && !card.classList.contains('sub-off');
      if (now && !shown && !busy && localStorage.getItem('userRole') === 'admin') load();
      shown = now;
    };
    const seen = new MutationObserver(check);
    [page, card].forEach((el) => seen.observe(el, { attributes: true, attributeFilter: ['class'] }));
    check();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
