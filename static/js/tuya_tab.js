// Tuya tab (#tiny-tuya): device cards with an On/Off pair per switch.
// The request sent to /send_tuya_command is unchanged; this file only adds
// layout, filtering and per-button feedback.

function _ttEl(tag, cls, text) {
    const el = document.createElement(tag);
    if (cls) el.className = cls;
    if (text != null) el.textContent = text;
    return el;
}

function _ttSwitchLabel(code, dp) {
    if (!code) return `DP ${dp}`;
    if (code === 'switch') return 'Power';
    const m = code.match(/^switch_(\d+)$/);
    if (m) return `Switch ${m[1]}`;
    const s = code.replace(/^switch_/, '').replace(/_/g, ' ');
    return s.charAt(0).toUpperCase() + s.slice(1);
}

function _ttStatus(text) {
    const el = document.getElementById('device-loading');
    if (el) el.textContent = text;
}

function _ttCount() {
    const cards = document.querySelectorAll('#tuya-devices-container .tt-card');
    const shown = [...cards].filter(c => !c.hidden).length;
    _ttStatus(cards.length === shown ? `${cards.length} devices` : `${shown} of ${cards.length} devices`);
}

function filterTuyaDevices() {
    const q = (document.getElementById('tt-filter')?.value || '').trim().toLowerCase();
    document.querySelectorAll('#tuya-devices-container .tt-card').forEach(card => {
        card.hidden = q !== '' && !card.dataset.search.includes(q);
    });
    _ttCount();
}

function _ttMessage(container, text, isError) {
    const p = _ttEl('div', 'tt-msg' + (isError ? ' tt-msg--error' : ''), text);
    if (isError) {
        const btn = _ttEl('button', 'btn tt-small', 'Try again');
        btn.type = 'button';
        btn.onclick = () => loadDevices(true);
        p.appendChild(btn);
    }
    container.replaceChildren(p);
}

function _ttCard(d) {
    const card = _ttEl('section', 'tt-card');
    card.dataset.search = `${d.name || ''} ${d.ip || ''}`.toLowerCase();

    const head = _ttEl('header', 'tt-card__head');
    head.append(_ttEl('h3', 'tt-card__name', d.name || d.id), _ttEl('span', 'tt-card__ip', d.ip));
    card.appendChild(head);

    const switches = Object.entries(d.mapping || {}).filter(([, info]) => info && info.type === 'Boolean');
    if (!switches.length) {
        card.appendChild(_ttEl('p', 'tt-card__none', 'No on/off switches on this device.'));
        return card;
    }
    const list = _ttEl('ul', 'tt-switches');
    switches.forEach(([dp, info]) => {
        const row = _ttEl('li', 'tt-switch');
        row.appendChild(_ttEl('span', 'tt-switch__name', _ttSwitchLabel(info.code, dp)));
        const seg = _ttEl('div', 'tt-seg');
        seg.setAttribute('role', 'group');
        seg.setAttribute('aria-label', `${d.name} ${_ttSwitchLabel(info.code, dp)}`);
        [[true, 'On'], [false, 'Off']].forEach(([state, label]) => {
            const b = _ttEl('button', 'tt-seg__btn', label);
            b.type = 'button';
            b.dataset.state = state ? 'on' : 'off';
            b.onclick = () => sendTuyaCommand(d.id, dp, state, b);
            seg.appendChild(b);
        });
        row.appendChild(seg);
        list.appendChild(row);
    });
    card.appendChild(list);
    return card;
}

function loadDevices(force) {
    const container = document.getElementById('tuya-devices-container');
    if (!container) return;
    const refresh = document.getElementById('tt-refresh');
    if (refresh) refresh.disabled = true;
    _ttStatus('Loading…');
    if (!container.querySelector('.tt-card')) {
        container.replaceChildren(...[0, 1, 2].map(() => _ttEl('div', 'tt-card tt-card--skeleton')));
    }

    getTuyaDevices(force)
        .then(devices => {
            const withIp = devices.filter(d => d.ip && String(d.ip).trim() !== '');
            if (!withIp.length) {
                _ttMessage(container, devices.length
                    ? 'No devices have a LAN IP yet. Run "Scan for devices".'
                    : 'No devices found. Run "Scan for devices".');
                _ttStatus('');
                return;
            }
            withIp.sort((a, b) => String(a.name).localeCompare(String(b.name)));
            container.replaceChildren(...withIp.map(_ttCard));
            filterTuyaDevices();
        })
        .catch(err => {
            _ttMessage(container, `Couldn't load devices (${err.message || err}).`, true);
            _ttStatus('');
        })
        .finally(() => { if (refresh) refresh.disabled = false; });
}

function runWizard() {
    if (!confirm('Scan the network for Tuya devices?\n\nThis runs the TinyTuya wizard and can take a minute.')) return;
    const btn = document.getElementById('tt-wizard');
    if (btn) { btn.disabled = true; btn.textContent = 'Scanning…'; }
    _ttStatus('Scanning the network…');
    fetch('/run_wizard', { method: 'POST' })
        .then(r => r.json())
        .then(res => {
            _ttStatus(res.message || 'Scan complete');
            if (res.status === 'success') loadDevices(true);
        })
        .catch(() => _ttStatus('Scan failed: network error'))
        .finally(() => { if (btn) { btn.disabled = false; btn.textContent = 'Scan for devices'; } });
}

function sendTuyaCommand(deviceId, dp, state, btn) {
    const seg = btn && btn.parentElement;
    const who = btn?.closest('.tt-card')?.querySelector('.tt-card__name')?.textContent || 'Device';
    if (seg) seg.querySelectorAll('button').forEach(b => { b.disabled = true; delete b.dataset.result; });
    if (btn) btn.dataset.result = 'busy';
    const finish = (ok) => {
        if (!btn) return;
        btn.dataset.result = ok ? 'ok' : 'err';
        if (ok) seg.querySelectorAll('button').forEach(b => b.classList.toggle('is-active', b === btn));
        seg.querySelectorAll('button').forEach(b => { b.disabled = false; });
        if (!ok) setTimeout(() => { delete btn.dataset.result; }, 3000);
    };
    return fetch('/send_tuya_command', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ device_id: deviceId, dps: { [dp]: state } })
    })
    .then(r => r.json().catch(() => ({})).then(data => {
        finish(r.ok);
        if (!r.ok) _ttStatus(`${who}: ${data.message || `failed (HTTP ${r.status})`}`);
    }))
    .catch(err => { finish(false); _ttStatus(`${who}: ${err.message || err}`); });
}
