/* PTZ joystick for the fullscreen CCTV camera: all signed-in users; saving a position (pin) is admin only.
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

    // slot: 1 to 4, or null for home
    async function positionAction(camId, action, slot) {
        const res = await fetch(`/api/cctv_ptz/${encodeURIComponent(camId)}/home`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(slot === null ? { action } : { action, slot }),
        });
        if (res.status === 429) return { ok: false, message: 'Busy, try again' };
        const data = await res.json().catch(() => ({}));
        return { ok: res.ok, message: data.message || `Error ${res.status}` };
    }

    /* Row 1 2 3 4 Home: tap = go there. The pin (admin) turns the same row into
       "save this view to..."; the next tap saves, or the pin again cancels. */
    function addPositions(pad, camId, info) {
        const saved = new Set(info.positions[camId] || []);
        if (info.homes.has(camId)) saved.add(null);
        const label = (slot) => (slot === null ? 'home' : `position ${slot}`);
        const row = document.createElement('div');
        row.className = 'ptz-positions';
        row.setAttribute('role', 'group');
        let picking = false;
        let busy = false;
        let pin = null;

        const paint = () => {
            row.dataset.picking = String(picking);
            row.setAttribute('aria-label', picking ? 'Save this view to' : 'Go to a saved position');
            row.querySelectorAll('button').forEach(b => {
                const slot = b.dataset.slot === 'home' ? null : Number(b.dataset.slot);
                const has = saved.has(slot);
                b.disabled = busy || (!picking && !has);
                b.dataset.saved = String(has);
                const text = picking ? `Save this view as ${label(slot)}${has ? ' (replaces the old one)' : ''}`
                    : has ? `Go to ${label(slot)}` : `Nothing saved for ${label(slot)} yet`;
                b.setAttribute('aria-label', text);
                b.title = text;
            });
            if (pin) {
                pin.disabled = busy;
                pin.setAttribute('aria-pressed', String(picking));
            }
        };

        const run = async (action, slot) => {
            busy = true;
            paint();
            setStatus(pad, action === 'save' ? 'Saving\u2026' : `Going to ${label(slot)}\u2026`, 'busy');
            const r = await positionAction(camId, action, slot).catch(() => ({ ok: false, message: 'Offline' }));
            busy = false;
            if (r.ok && action === 'save') {
                saved.add(slot);
                if (slot === null) info.homes.add(camId);
                else info.positions[camId] = [...saved].filter(n => n !== null);
            }
            const done = action !== 'save' ? (slot === null ? 'Back home' : `At position ${slot}`)
                : slot !== null ? `Position ${slot} saved`
                : info.autoOff.has(camId) ? 'Home saved. Auto return is off for this camera'
                : `Home saved. Returns here after ${info.idleMinutes} min idle`;
            setStatus(pad, r.ok ? done : r.message, r.ok ? '' : 'error');
            paint();
        };

        [1, 2, 3, 4, null].forEach(slot => {
            const b = document.createElement('button');
            b.type = 'button';
            b.className = 'ptz-btn';
            b.dataset.slot = slot === null ? 'home' : String(slot);
            b.textContent = slot === null ? '\u{1F3E0}' : String(slot);
            b.addEventListener('click', (e) => {
                e.stopPropagation();
                if (!picking) { run('go', slot); return; }
                if (saved.has(slot) && !confirm(`Replace the saved ${label(slot)} with this view?`)) return;
                picking = false;
                run('save', slot);
            });
            row.appendChild(b);
        });
        pad.appendChild(row);

        if (isAdmin()) { // members may go to a position, not change it
            pin = document.createElement('button');
            pin.type = 'button';
            pin.className = 'ptz-btn ptz-save';
            pin.textContent = '\u{1F4CC}';
            pin.setAttribute('aria-label', 'Save this view');
            pin.title = 'Save this view';
            pin.addEventListener('click', (e) => {
                e.stopPropagation();
                picking = !picking;
                setStatus(pad, picking ? 'Save this view to: 1, 2, 3, 4 or home?' : '', '');
                paint();
            });
            pad.querySelector('.ptz-zoom').appendChild(pin);
        }
        paint();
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

    function buildPad(camId, info) {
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
        addPositions(pad, camId, info);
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

    let ptzCams = null; // promise of {cams, homes, positions, idleMinutes, autoOff} (asked once per page)
    function loadPtzCams() {
        if (!ptzCams) {
            ptzCams = fetch('/api/cctv_ptz/cams')
                .then(r => (r.ok ? r.json() : { cams: [] }))
                .then(d => ({ cams: new Set(d.cams || []), homes: new Set(d.homes || []), positions: d.positions || {}, idleMinutes: d.idle_minutes || 5, autoOff: new Set(d.auto_off || []) }))
                .catch(() => { ptzCams = null; return { cams: new Set(), homes: new Set(), positions: {}, idleMinutes: 5, autoOff: new Set() }; });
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
        if (want && stillFull && !existing) card.appendChild(buildPad(camId, info));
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
