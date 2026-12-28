/* Settings → Camera alarm: minutes without joystick use before a camera returns home,
 * and which cameras do that automatically.
 * Loads when the section comes on screen. Server: /api/cctv_ptz/settings (admin only). */
(function () {
    const URL = '/api/cctv_ptz/settings';

    function init() {
        const page = document.getElementById('cctv-alarm-settings');
        const form = document.getElementById('ptz-settings');
        if (!page || !form) return;
        const input = document.getElementById('ptz-idle-min');
        const save = document.getElementById('ptz-idle-save');
        const feedback = document.getElementById('ptz-idle-feedback');
        const list = document.getElementById('ptz-auto-cams');
        const boxes = () => Array.from(list.querySelectorAll('input[type="checkbox"]'));

        const say = (text, isError) => {
            feedback.textContent = text;
            feedback.className = 'ca-feedback' + (isError ? ' ca-feedback--bad' : text ? ' ca-feedback--ok' : '');
        };
        const lock = (on) => { [input, save, ...boxes()].forEach((el) => { el.disabled = on; }); };

        function render(cameras) {
            list.textContent = cameras.length ? '' : 'No camera has a saved home yet.';
            cameras.forEach((cam) => {
                const label = document.createElement('label');
                label.className = 'ca-check';
                label.style.minHeight = '44px';
                const box = document.createElement('input');
                box.type = 'checkbox';
                box.dataset.camId = cam.id;
                box.checked = cam.auto_home;
                label.append(box, document.createTextNode(cam.name));
                list.append(label);
            });
        }

        async function request(options) {
            const res = await fetch(URL, options);
            const data = await res.json().catch(() => ({}));
            if (!res.ok) throw new Error(data.message || `Error ${res.status}`);
            return data;
        }

        async function load() {
            lock(true);
            say('Loading\u2026');
            try {
                const data = await request();
                input.value = data.idle_minutes;
                render(data.cameras || []);
                lock(false);
                say('');
            } catch (err) {
                say(`Could not load: ${err.message}. Reopen this page to retry.`, true);
            }
        }

        form.addEventListener('submit', async (e) => {
            e.preventDefault();
            const minutes = Number(input.value);
            if (!Number.isInteger(minutes) || minutes < 1 || minutes > 120) {
                say('Enter whole minutes from 1 to 120', true);
                input.focus();
                return;
            }
            lock(true);
            say('Saving\u2026');
            try {
                const data = await request({
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        idle_minutes: minutes,
                        auto_home: Object.fromEntries(boxes().map((box) => [box.dataset.camId, box.checked])),
                    }),
                });
                input.value = data.idle_minutes;
                render(data.cameras || []);
                say('Saved');
                if (window.cctvPtz) window.cctvPtz.reload();
            } catch (err) {
                say(`Not saved: ${err.message}`, true);
            }
            lock(false);
        });

        let shown = false;
        const check = () => {
            const now = !page.classList.contains('hidden') && !page.classList.contains('sub-off');
            if (now && !shown && localStorage.getItem('userRole') === 'admin') load();
            shown = now;
        };
        new MutationObserver(check).observe(page, { attributes: true, attributeFilter: ['class'] });
        check();
    }

    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
})();
