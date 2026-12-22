/* PTZ joystick for the fullscreen CCTV camera: all signed-in users; "Save as home" is admin only.
 * Each press asks the server for one short nudge (move then stop), so the camera
 * can never keep moving if a release is lost. Holding repeats nudges back to back.
 * The server checks the role; hiding things here is only for looks. */
(function () {
    const BUTTONS = [
        ['up', '\u25b2', 'Tilt up'], ['left', '\u25c0', 'Pan left'], ['right', '\u25b6', 'Pan right'],
        ['down', '\u25bc', 'Tilt down'], ['zoom_in', '+', 'Zoom in'], ['zoom_out', '\u2212', 'Zoom out'],
    ];

    // Step size: how long one tap moves (secs) and how fast the motor turns (speed 1-8).
    const STEPS = [
        ['fine', 'Fine', 0.12, 1], ['small', 'Small', 0.2, 3],
        ['medium', 'Med', 0.3, 4], ['big', 'Big', 0.45, 5],
    ];
    const STEP_KEY = 'cctvPtzStep';
    function currentStep() {
        const id = localStorage.getItem(STEP_KEY);
        return STEPS.find(s => s[0] === id) || STEPS[1];
    }

    function addStepPicker(pad) {
        const row = document.createElement('div');
        row.className = 'ptz-step';
        row.setAttribute('role', 'radiogroup');
        row.setAttribute('aria-label', 'Step size per tap');
        const paint = () => {
            const cur = currentStep()[0];
            row.querySelectorAll('button').forEach(b => {
                const on = b.dataset.step === cur;
                b.setAttribute('aria-checked', String(on));
                b.tabIndex = on ? 0 : -1;
            });
        };
        STEPS.forEach(([id, label]) => {
            const b = document.createElement('button');
            b.type = 'button';
            b.dataset.step = id;
            b.textContent = label;
            b.setAttribute('role', 'radio');
            b.addEventListener('click', (e) => {
                e.stopPropagation();
                localStorage.setItem(STEP_KEY, id);
                paint();
            });
            row.appendChild(b);
        });
        paint();
        pad.appendChild(row);
    }

    function isAdmin() {
        return localStorage.getItem('userRole') === 'admin';
    }

    function isSignedIn() {
        return isAdmin() || localStorage.getItem('userRole') === 'member';
    }

    function setStatus(pad, text, kind) {
        const el = pad.querySelector('.ptz-status');
        el.textContent = text || '';
        el.dataset.kind = kind || '';
    }

    async function nudge(camId, direction) {
        const step = currentStep();
        const res = await fetch(`/api/cctv_ptz/${encodeURIComponent(camId)}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ direction, secs: step[2], speed: step[3] }),
        });
        if (res.status === 429) return { ok: true };
        const data = await res.json().catch(() => ({}));
        return { ok: res.ok, message: data.message || `Error ${res.status}` };
    }

    async function homeAction(camId, action) {
        const res = await fetch(`/api/cctv_ptz/${encodeURIComponent(camId)}/home`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ action }),
        });
        if (res.status === 429) return { ok: false, message: 'Busy, try again' };
        const data = await res.json().catch(() => ({}));
        return { ok: res.ok, message: data.message || `Error ${res.status}` };
    }

    function addHomeButtons(pad, camId, hasHome) {
        const go = document.createElement('button');
        go.type = 'button';
        go.className = 'ptz-btn ptz-home';
        go.textContent = '\u{1F3E0}';
        go.setAttribute('aria-label', 'Go to home position');
        go.disabled = !hasHome;
        go.title = hasHome ? 'Go home' : 'No home saved yet';
        const run = async (btn, action, busyText, doneText) => {
            btn.disabled = true;
            setStatus(pad, busyText, 'busy');
            const r = await homeAction(camId, action).catch(() => ({ ok: false, message: 'Offline' }));
            btn.disabled = false;
            setStatus(pad, r.ok ? doneText : r.message, r.ok ? '' : 'error');
            return r.ok;
        };
        go.addEventListener('click', (e) => {
            e.stopPropagation();
            run(go, 'go', 'Going home\u2026', 'Back home');
        });
        pad.querySelector('.ptz-dpad').appendChild(go);
        if (!isAdmin()) return; // members may go home, not change it

        const save = document.createElement('button');
        save.type = 'button';
        save.className = 'ptz-btn ptz-save';
        save.textContent = '\u{1F4CC}';
        save.setAttribute('aria-label', 'Save this view as home');
        save.title = 'Save as home';
        save.addEventListener('click', async (e) => {
            e.stopPropagation();
            const mins = (await loadPtzCams()).idleMinutes;
            if (!confirm(`Save this view as home? The camera returns here after ${mins} min without joystick use.`)) return;
            if (await run(save, 'save', 'Saving\u2026', 'Home saved')) {
                go.disabled = false;
                go.title = 'Go home';
                loadPtzCams().then(d => d.homes.add(camId));
            }
        });
        pad.querySelector('.ptz-zoom').appendChild(save);
    }

    function bindButton(pad, btn, camId) {
        let held = false;
        const run = async () => {
            setStatus(pad, 'Moving\u2026', 'busy');
            while (held) {
                const r = await nudge(camId, btn.dataset.dir).catch(() => ({ ok: false, message: 'Offline' }));
                if (!r.ok) { held = false; setStatus(pad, r.message, 'error'); return; }
            }
            setStatus(pad, '', '');
        };
        const start = (e) => {
            e.preventDefault();
            e.stopPropagation();
            if (held) return;
            held = true;
            btn.setPointerCapture && e.pointerId !== undefined && btn.setPointerCapture(e.pointerId);
            run();
        };
        const stop = () => { held = false; };
        btn.addEventListener('pointerdown', start);
        ['pointerup', 'pointercancel', 'lostpointercapture', 'pointerleave'].forEach(ev => btn.addEventListener(ev, stop));
        btn.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') start(e); });
        btn.addEventListener('keyup', stop);
        btn.addEventListener('click', (e) => e.stopPropagation());
    }

    function buildPad(camId, hasHome) {
        const pad = document.createElement('div');
        pad.className = 'ptz-pad';
        pad.setAttribute('role', 'group');
        pad.setAttribute('aria-label', 'Camera joystick');
        pad.innerHTML = '<div class="ptz-dpad"></div><div class="ptz-zoom"></div><div class="ptz-status" aria-live="polite"></div>';
        BUTTONS.forEach(([dir, glyph, label]) => {
            const b = document.createElement('button');
            b.type = 'button';
            b.className = `ptz-btn ptz-${dir}`;
            b.dataset.dir = dir;
            b.textContent = glyph;
            b.setAttribute('aria-label', label);
            pad.querySelector(dir.startsWith('zoom') ? '.ptz-zoom' : '.ptz-dpad').appendChild(b);
            bindButton(pad, b, camId);
        });
        addHomeButtons(pad, camId, !!hasHome);
        addStepPicker(pad);
        pad.addEventListener('click', (e) => e.stopPropagation());
        pad.hidden = true; // shown with the toggle button

        const wrap = document.createElement('div');
        wrap.className = 'ptz-wrap';
        const toggle = document.createElement('button');
        toggle.type = 'button';
        toggle.className = 'ptz-toggle';
        toggle.textContent = '\u2725';
        toggle.setAttribute('aria-label', 'Show camera joystick');
        toggle.setAttribute('aria-expanded', 'false');
        toggle.addEventListener('click', (e) => {
            e.stopPropagation();
            pad.hidden = !pad.hidden;
            toggle.setAttribute('aria-expanded', String(!pad.hidden));
            toggle.setAttribute('aria-label', pad.hidden ? 'Show camera joystick' : 'Hide camera joystick');
        });
        wrap.append(pad, toggle);
        return wrap;
    }

    let ptzCams = null; // promise of {cams, homes} id sets (asked once per page)
    function loadPtzCams() {
        if (!ptzCams) {
            ptzCams = fetch('/api/cctv_ptz/cams')
                .then(r => (r.ok ? r.json() : { cams: [] }))
                .then(d => ({ cams: new Set(d.cams || []), homes: new Set(d.homes || []), idleMinutes: d.idle_minutes || 5 }))
                .catch(() => { ptzCams = null; return { cams: new Set(), homes: new Set(), idleMinutes: 5 }; });
        }
        return ptzCams;
    }

    async function sync(card) {
        const camId = card.dataset.camId;
        const wantFull = card.classList.contains('is-fullscreen') && isSignedIn() && camId;
        const info = wantFull ? await loadPtzCams() : null;
        const want = wantFull && info.cams.has(camId);
        const existing = card.querySelector(':scope > .ptz-wrap');
        const stillFull = card.classList.contains('is-fullscreen');
        if (want && stillFull && !existing) card.appendChild(buildPad(camId, info.homes.has(camId)));
        if ((!want || !stillFull) && existing) existing.remove();
    }

    function init() {
        const grid = document.getElementById('dynamic-cctv-grid');
        if (!grid) return;
        new MutationObserver((muts) => {
            muts.forEach(m => {
                if (m.type === 'attributes' && m.target.classList.contains('cctv-card')) sync(m.target);
                m.addedNodes && m.addedNodes.forEach(n => n.classList && n.classList.contains('cctv-card') && sync(n));
            });
        }).observe(grid, { childList: true, subtree: true, attributes: true, attributeFilter: ['class'] });
        grid.querySelectorAll('.cctv-card').forEach(sync);
    }

    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
    window.cctvPtz = { buildPad, sync, reload: () => { ptzCams = null; } };
})();
