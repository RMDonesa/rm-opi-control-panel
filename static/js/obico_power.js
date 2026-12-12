// Obico card on the Printers tab. fetchPrinterStatus() in scripts.js feeds it every poll.
(() => {
  const STALE_SECS = 900; // the Pi re-checks the NAS at least every 5 minutes

  const LABELS = {
    checking: ['Checking…', 'idle'],
    running: ['Running', 'ok'],
    starting: ['Starting…', 'warn'],
    stopping: ['Stopping…', 'warn'],
    stopped: ['Stopped', 'idle'],
    missing: ['Not found on the NAS', 'bad'],
    unreachable: ['NAS unreachable', 'bad'],
  };

  function detail(o, now) {
    if (o.state === 'checking') return 'Waiting for the NAS to report.';
    if (o.checked_at && now - o.checked_at > STALE_SECS) {
      return `Last checked ${Math.round((now - o.checked_at) / 60)} min ago.`;
    }
    if (o.state === 'unreachable') return 'Retrying. Cannot confirm prints are being watched.';
    if (o.state === 'missing') return 'Check Docker on the NAS. Prints are not being watched.';
    if (o.state === 'starting') return 'This usually takes about a minute.';
    if (o.mode === 'on') return 'Stays on even with the printers off.';
    if (!o.monitoring) return 'Printer monitoring is paused, so Obico is left as it is.';
    if (o.stops_at) {
      const mins = Math.max(1, Math.ceil((o.stops_at - now) / 60));
      return `Printers are offline. Stops in ${mins} min.`;
    }
    if (o.state === 'stopped') return 'Starts when a printer turns on.';
    return 'Stops 10 min after both printers go offline.';
  }

  window.renderObicoPower = (o) => {
    const stateEl = document.getElementById('obico-state');
    const detailEl = document.getElementById('obico-detail');
    if (!stateEl || !detailEl) return;
    const set = (el, text) => { if (el.textContent !== text) el.textContent = text; };
    const buttons = document.querySelectorAll('[data-obico-mode]');
    if (!o) {
      set(stateEl, 'Status unavailable');
      stateEl.dataset.tone = 'bad';
      set(detailEl, 'The dashboard is not responding. Retrying.');
      buttons.forEach((b) => { b.disabled = true; });
      return;
    }
    const now = Date.now() / 1000;
    const [label, tone] = LABELS[o.state] || LABELS.checking;
    const stale = o.checked_at && now - o.checked_at > STALE_SECS;
    set(stateEl, label);
    stateEl.dataset.tone = stale ? 'idle' : tone;
    set(detailEl, detail(o, now));
    buttons.forEach((b) => {
      b.disabled = false;
      b.setAttribute('aria-pressed', String(b.dataset.obicoMode === o.mode));
    });
  };

  document.addEventListener('click', async (e) => {
    const btn = e.target.closest?.('[data-obico-mode]');
    if (!btn || btn.disabled || btn.getAttribute('aria-pressed') === 'true') return;
    btn.disabled = true;
    try {
      const res = await fetch('/api/printers/obico-mode', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ mode: btn.dataset.obicoMode }),
      });
      const data = await res.json();
      if (!data.success) throw new Error(data.error || 'Request failed');
      window.renderObicoPower(data.obico);
    } catch (err) {
      btn.disabled = false;
      document.getElementById('obico-detail').textContent = `Could not change the mode: ${err.message}`;
    }
  });
})();
