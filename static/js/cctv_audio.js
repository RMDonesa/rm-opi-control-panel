/* Listen and hold-to-talk on the fullscreen CCTV camera (all signed-in members).
 * Listen: an <audio> tag plays /api/cctv_audio/<cam>/listen (AAC from go2rtc).
 * Talk: walkie-talkie. Hold the mic, speak, let go; the clip plays on the camera
 * a second or two later. Recording stops by itself after MAX_SECS. */
(function () {
    const MAX_SECS = 30;
    const MIN_MS = 500;
    const MIC_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 14a3 3 0 0 0 3-3V5a3 3 0 0 0-6 0v6a3 3 0 0 0 3 3zm5-3a5 5 0 0 1-10 0H5a7 7 0 0 0 6 6.92V21h2v-3.08A7 7 0 0 0 19 11z"/></svg>';
    const SPK_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 9v6h4l5 5V4L7 9H3zm13.5 3A4.5 4.5 0 0 0 14 8v8a4.5 4.5 0 0 0 2.5-4zM14 3.2v2.1a7 7 0 0 1 0 13.4v2.1a9 9 0 0 0 0-17.6z"/></svg>';
    let capsPromise = null;
    let micStream = null;

    function signedIn() {
        return ['admin', 'member'].includes(localStorage.getItem('userRole'));
    }

    function loadCaps() {
        if (!capsPromise) {
            capsPromise = fetch('/api/cctv_audio/caps')
                .then(r => (r.ok ? r.json() : { cams: {} }))
                .then(d => d.cams || {})
                .catch(() => { capsPromise = null; return {}; });
        }
        return capsPromise;
    }

    function pickMime() {
        const types = ['audio/webm;codecs=opus', 'audio/mp4', 'audio/ogg;codecs=opus', 'audio/webm'];
        return types.find(t => window.MediaRecorder && MediaRecorder.isTypeSupported(t)) || '';
    }

    function makeBtn(cls, svg, label) {
        const b = document.createElement('button');
        b.type = 'button';
        b.className = `cam-audio-btn ${cls}`;
        b.innerHTML = svg;
        b.setAttribute('aria-label', label);
        b.addEventListener('click', (e) => e.stopPropagation());
        return b;
    }

    function buildListen(bar, camId, say) {
        const btn = makeBtn('cam-listen', SPK_SVG, 'Listen to camera');
        btn.setAttribute('aria-pressed', 'false');
        let audio = null;
        const stop = () => {
            if (audio) { audio.pause(); audio.removeAttribute('src'); audio.load(); audio = null; }
            btn.setAttribute('aria-pressed', 'false');
            btn.dataset.state = '';
        };
        btn.addEventListener('click', () => {
            if (audio) { stop(); say(''); return; }
            audio = new Audio(`/api/cctv_audio/${encodeURIComponent(camId)}/listen?t=${Date.now()}`);
            btn.setAttribute('aria-pressed', 'true');
            btn.dataset.state = 'busy';
            say('Connecting\u2026');
            audio.addEventListener('playing', () => { btn.dataset.state = 'on'; say('Listening'); });
            audio.addEventListener('error', () => { stop(); say('Camera audio unavailable', 'error'); });
            audio.play().catch(() => { stop(); say('Tap again to listen', 'error'); });
        });
        bar._stopListen = stop;
        return btn;
    }

    function buildTalk(bar, camId, say) {
        const btn = makeBtn('cam-talk', MIC_SVG, 'Hold to talk');
        let rec = null, chunks = [], started = 0, timer = null, held = false;

        async function send(blob) {
            say('Sending\u2026', 'busy');
            const fd = new FormData();
            fd.append('clip', blob, 'clip');
            try {
                const r = await fetch(`/api/cctv_audio/${encodeURIComponent(camId)}/talk`, { method: 'POST', body: fd });
                const d = await r.json().catch(() => ({}));
                if (r.ok) say('Sent'); else say(r.status === 429 ? 'Wait a moment' : (d.message || 'Not sent'), 'error');
            } catch (_) { say('Offline', 'error'); }
        }

        function finish() {
            clearInterval(timer);
            btn.dataset.state = '';
            if (rec && rec.state !== 'inactive') rec.stop();
        }

        async function start(e) {
            e.preventDefault();
            e.stopPropagation();
            if (held) return;
            held = true;
            if (!micStream) {
                try {
                    micStream = await navigator.mediaDevices.getUserMedia({ audio: true });
                    say('Mic ready. Hold to talk');
                } catch (_) { say('Microphone blocked', 'error'); }
                held = false;
                return; // the permission prompt broke the hold; next press records
            }
            const mime = pickMime();
            rec = new MediaRecorder(micStream, mime ? { mimeType: mime } : undefined);
            chunks = [];
            rec.ondataavailable = (ev) => ev.data && ev.data.size && chunks.push(ev.data);
            rec.onstop = () => {
                const long = Date.now() - started >= MIN_MS;
                const blob = new Blob(chunks, { type: (rec.mimeType || mime || 'audio/webm') });
                if (long && blob.size) send(blob); else say('Hold the mic while you speak');
            };
            started = Date.now();
            rec.start();
            btn.dataset.state = 'on';
            say(`Talking\u2026 0s`, 'busy');
            timer = setInterval(() => {
                const s = Math.floor((Date.now() - started) / 1000);
                say(`Talking\u2026 ${s}s`, 'busy');
                if (s >= MAX_SECS) { held = false; finish(); }
            }, 250);
        }

        const end = () => { if (!held) return; held = false; finish(); };
        btn.addEventListener('pointerdown', start);
        ['pointerup', 'pointercancel', 'lostpointercapture'].forEach(ev => btn.addEventListener(ev, end));
        btn.addEventListener('pointerdown', (e) => btn.setPointerCapture && btn.setPointerCapture(e.pointerId));
        btn.addEventListener('contextmenu', (e) => e.preventDefault());
        bar._stopTalk = () => { held = false; finish(); };
        return btn;
    }

    function buildBar(camId, caps) {
        const bar = document.createElement('div');
        bar.className = 'cam-audio';
        bar.innerHTML = '<div class="cam-audio-status" aria-live="polite"></div><div class="cam-audio-row"></div>';
        const status = bar.querySelector('.cam-audio-status');
        let clearT = null;
        const say = (text, kind) => {
            status.textContent = text || '';
            status.dataset.kind = kind || '';
            clearTimeout(clearT);
            if (text && !kind) clearT = setTimeout(() => { if (status.textContent === text) status.textContent = ''; }, 2500);
        };
        const row = bar.querySelector('.cam-audio-row');
        if (caps.listen) row.appendChild(buildListen(bar, camId, say));
        if (caps.talk && navigator.mediaDevices && window.MediaRecorder) row.appendChild(buildTalk(bar, camId, say));
        bar.addEventListener('click', (e) => e.stopPropagation());
        return row.children.length ? bar : null;
    }

    function teardown(bar) {
        bar._stopListen && bar._stopListen();
        bar._stopTalk && bar._stopTalk();
        bar.remove();
        if (micStream && !document.querySelector('.cam-audio .cam-talk')) {
            micStream.getTracks().forEach(t => t.stop());
            micStream = null;
        }
    }

    async function sync(card) {
        const camId = card.dataset.camId;
        const full = () => card.classList.contains('is-fullscreen');
        const existing = card.querySelector(':scope > .cam-audio');
        if (!full() || !signedIn() || !camId) { if (existing) teardown(existing); return; }
        if (existing) return;
        const caps = (await loadCaps())[camId] || {};
        if (!full() || card.querySelector(':scope > .cam-audio')) return;
        const bar = buildBar(camId, caps);
        if (bar) card.appendChild(bar);
    }

    function init() {
        const grid = document.getElementById('dynamic-cctv-grid');
        if (!grid) return;
        new MutationObserver((muts) => {
            muts.forEach(m => {
                if (m.type === 'attributes' && m.target.classList.contains('cctv-card')) sync(m.target);
                m.addedNodes && m.addedNodes.forEach(n => n.classList && n.classList.contains('cctv-card') && sync(n));
                m.removedNodes && m.removedNodes.forEach(n => {
                    const bar = n.querySelector && n.querySelector('.cam-audio');
                    if (bar) teardown(bar);
                });
            });
        }).observe(grid, { childList: true, subtree: true, attributes: true, attributeFilter: ['class'] });
        grid.querySelectorAll('.cctv-card').forEach(sync);
    }

    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
})();
