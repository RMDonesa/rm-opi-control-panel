/* Admin-only PTZ joystick for the fullscreen CCTV camera.
 * Each press asks the server for one short nudge (move then stop), so the camera
 * can never keep moving if a release is lost. Holding repeats nudges back to back.
 * The server checks the admin role; hiding the pad here is only for looks. */
(function () {
    const BUTTONS = [
        ['up', '\u25b2', 'Tilt up'], ['left', '\u25c0', 'Pan left'], ['right', '\u25b6', 'Pan right'],
        ['down', '\u25bc', 'Tilt down'], ['zoom_in', '+', 'Zoom in'], ['zoom_out', '\u2212', 'Zoom out'],
    ];

    function isAdmin() {
        return localStorage.getItem('userRole') === 'admin';
    }

    function setStatus(pad, text, kind) {
        const el = pad.querySelector('.ptz-status');
        el.textContent = text || '';
        el.dataset.kind = kind || '';
    }

    async function nudge(camId, direction) {
        const res = await fetch(`/api/cctv_ptz/${encodeURIComponent(camId)}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ direction }),
        });
        if (res.status === 429) return { ok: true };
        const data = await res.json().catch(() => ({}));
        return { ok: res.ok, message: data.message || `Error ${res.status}` };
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

    function buildPad(camId) {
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

    let ptzCams = null; // promise of camera ids that can pan/tilt (asked once per page)
    function loadPtzCams() {
        if (!ptzCams) {
            ptzCams = fetch('/api/cctv_ptz/cams')
                .then(r => (r.ok ? r.json() : { cams: [] }))
                .then(d => new Set(d.cams || []))
                .catch(() => { ptzCams = null; return new Set(); });
        }
        return ptzCams;
    }

    async function sync(card) {
        const camId = card.dataset.camId;
        const wantFull = card.classList.contains('is-fullscreen') && isAdmin() && camId;
        const want = wantFull && (await loadPtzCams()).has(camId);
        const existing = card.querySelector(':scope > .ptz-wrap');
        const stillFull = card.classList.contains('is-fullscreen');
        if (want && stillFull && !existing) card.appendChild(buildPad(camId));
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
    window.cctvPtz = { buildPad, sync };
})();
