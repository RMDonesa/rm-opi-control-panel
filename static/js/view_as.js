/* "View as member" (Settings → System) and the bar that switches back to admin.
 * The server changes the role of this login (view_as.py), then the page reloads. */
(function () {
    async function setView(member, btn, status) {
        btn.disabled = true;
        status.textContent = 'Switching\u2026';
        try {
            const res = await fetch('/api/view_as', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ member }),
            });
            const data = await res.json().catch(() => ({}));
            if (!res.ok) throw new Error(data.message || `Error ${res.status}`);
            localStorage.setItem('userRole', data.role);
            localStorage.removeItem('cachedDefaultTab'); // the two roles start on different tabs
            window.location.replace('/');
        } catch (err) {
            status.textContent = `Could not switch: ${err.message}`;
            btn.disabled = false;
        }
    }

    function init() {
        const enter = document.getElementById('view-as-enter');
        const exit = document.getElementById('view-as-exit');
        const bar = document.getElementById('view-as-bar');
        if (!enter || !exit || !bar) return;
        enter.addEventListener('click', () => setView(true, enter, document.getElementById('view-as-status')));
        exit.addEventListener('click', () => setView(false, exit, document.getElementById('view-as-bar-text')));
        if (localStorage.getItem('userRole') !== 'member') return;
        fetch('/api/view_as')
            .then(r => (r.ok ? r.json() : {}))
            .then(d => { bar.hidden = !d.viewing; })
            .catch(() => {}); // offline: reload shows the bar again
    }

    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
})();
