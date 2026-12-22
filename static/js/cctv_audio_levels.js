/* Settings → CCTV: Listen and Talk volume per camera (admin). Each slider saves when released.
 * Server: /api/cctv_audio/levels (cctv_audio_levels.py). */
(function () {
    const URL = '/api/cctv_audio/levels';
    const LABELS = { listen: 'Listen', talk: 'Talk' };

    async function request(options) {
        const res = await fetch(URL, options);
        const data = await res.json().catch(() => ({}));
        if (!res.ok) throw new Error(data.message || `Error ${res.status}`);
        return data;
    }

    function slider(cam, kind, min, max, say) {
        const row = document.createElement('label');
        row.className = 'cam-level';
        const name = document.createElement('span');
        name.textContent = LABELS[kind];
        const input = document.createElement('input');
        Object.assign(input, { type: 'range', className: 'sp__range', min, max, step: 10, value: cam[kind] });
        input.setAttribute('aria-label', `${cam.name} ${LABELS[kind]} volume`);
        const num = document.createElement('span');
        num.className = 'sp__num';
        const paint = () => {
            num.textContent = `${input.value}%`;
            input.setAttribute('aria-valuetext', num.textContent);
            input.style.setProperty('--pct', `${((input.value - min) / (max - min)) * 100}%`);
        };
        let saved = cam[kind];
        input.addEventListener('input', paint);
        input.addEventListener('change', async () => {
            const level = Number(input.value);
            input.disabled = true;
            say('Saving\u2026');
            try {
                await request({
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ cam: cam.id, kind, level }),
                });
                saved = level;
                say(`Saved: ${cam.name} ${LABELS[kind]} ${level}%`);
            } catch (err) {
                input.value = saved;
                paint();
                say(`Not saved: ${err.message}`, true);
            }
            input.disabled = false;
        });
        paint();
        row.append(name, input, num);
        return row;
    }

    function init() {
        const card = document.getElementById('cctv-audio-levels');
        const page = document.getElementById('settings-tab');
        if (!card || !page) return;
        const list = card.querySelector('.cam-levels');
        const status = card.querySelector('.ca-feedback');
        const say = (text, bad) => {
            status.textContent = text;
            status.className = 'ca-feedback' + (bad ? ' ca-feedback--bad' : text ? ' ca-feedback--ok' : '');
        };

        async function load() {
            list.replaceChildren();
            say('Loading\u2026');
            try {
                const data = await request();
                data.cams.forEach(cam => {
                    const kinds = Object.keys(LABELS).filter(k => cam[k] !== null);
                    if (!kinds.length) return;
                    const box = document.createElement('div');
                    const title = document.createElement('div');
                    title.className = 'cam-levels__name';
                    title.textContent = cam.name;
                    box.append(title, ...kinds.map(k => slider(cam, k, data.min, data.max, say)));
                    list.appendChild(box);
                });
                say(list.children.length ? '' : 'No camera sound found. The camera server may be offline; reopen this page to retry.',
                    !list.children.length);
            } catch (err) {
                say(`Could not load: ${err.message}. Reopen this page to retry.`, true);
            }
        }

        let shown = false;
        const check = () => {
            const now = !page.classList.contains('hidden') && !card.classList.contains('sub-off');
            if (now && !shown && localStorage.getItem('userRole') === 'admin') load();
            shown = now;
        };
        const seen = new MutationObserver(check);
        [page, card].forEach(el => seen.observe(el, { attributes: true, attributeFilter: ['class'] }));
        check();
    }

    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
})();
