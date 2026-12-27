// Solar Savings & SOCOTECO II Brownout Ledger on the Solar tab.
// Backend: /api/solar/ledger and /api/solar/rates* in solar_health.py. Keeps last good data on refresh errors.
(function () {
  'use strict';
  const REFRESH_MS = 60000;
  const VISIBLE_BROWNOUTS = 5;
  const $ = (id) => document.getElementById(id);
  const M = () => window.solarLedgerModel;
  const hasVal = (v) => v !== null && v !== undefined;
  const visible = () => $('solar-tab') && !$('solar-tab').classList.contains('hidden') && !document.hidden;
  let loaded = false;
  let lastData = null;

  function el(tag, text, cls) {
    const n = document.createElement(tag);
    if (text !== undefined) n.textContent = text;
    if (cls) n.className = cls;
    return n;
  }

  function linkBtn(text, onClick, ariaLabel) {
    const b = el('button', text, 'sl__link');
    b.type = 'button';
    if (ariaLabel) b.setAttribute('aria-label', ariaLabel);
    b.onclick = () => onClick(b);
    return b;
  }

  async function api(url, options) {
    const r = await fetch(url, options);
    const data = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(data.message || `Server error ${r.status}`);
    return data;
  }

  function openRateForm(month, rate, note) {
    const d = new Date();
    const cur = (lastData && lastData.savings && lastData.savings.current_month && lastData.savings.current_month.month)
      || `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}`;
    const target = month || cur;
    const saved = ((lastData && lastData.savings && lastData.savings.rates) || []).find((r) => r.month === target);
    const val = hasVal(rate) ? rate : (saved ? saved.php_per_kwh : '');
    $('sl-rate-form').hidden = false;
    $('sl-rate-open').setAttribute('aria-expanded', 'true');
    $('sl-rate-month').value = target;
    $('sl-rate-val').value = val === '' ? '' : String(val);
    $('sl-rate-note').value = note !== undefined ? note : (saved && saved.source !== 'auto' ? saved.note : '');
    $('sl-rate-err').textContent = '';
    $('sl-rate-val').focus();
  }

  function closeRateForm() {
    $('sl-rate-form').hidden = true;
    $('sl-rate-open').setAttribute('aria-expanded', 'false');
    $('sl-rate-err').textContent = '';
  }

  function renderSavings(sav, canEdit) {
    const m = M();
    const cur = sav.current_month || {};
    const life = sav.lifetime || {};
    $('sl-month-label').textContent = `This month (${m.fmtMonth(cur.month)})`;
    $('sl-month-php').textContent = hasVal(cur.saved_php) ? m.fmtPhp(cur.saved_php) : m.fmtKwh(cur.self_kwh);
    $('sl-month-sub').textContent = [
      hasVal(cur.saved_php) ? `${m.fmtKwh(cur.self_kwh)} solar` : '',
      hasVal(cur.self_pct) ? `${Math.round(cur.self_pct)}% self-powered` : '',
      hasVal(cur.rate) ? `${m.fmtRate(cur.rate)}${cur.carried ? ' (carried)' : ''}` : (canEdit ? 'Sync or set rate for PHP' : 'Rate not set yet'),
    ].filter(Boolean).join(' · ');

    $('sl-life-php').textContent = hasVal(life.saved_php) ? m.fmtPhp(life.saved_php) : m.fmtKwh(life.self_kwh);
    $('sl-life-sub').textContent = [
      hasVal(life.saved_php) ? `${m.fmtKwh(life.self_kwh)} solar` : '',
      life.total_months ? `${life.total_months} ${life.total_months === 1 ? 'month' : 'months'}` : '',
      hasVal(life.self_pct) ? `${Math.round(life.self_pct)}% self-powered` : '',
    ].filter(Boolean).join(' · ') || 'Waiting for daily data';

    const hint = $('sl-rate-hint');
    hint.replaceChildren();
    if (life.unrated_first_month) {
      const msg = life.rated_months
        ? `Lifetime PHP covers ${life.rated_months} of ${life.total_months} months. Earlier months from ${m.fmtMonth(life.unrated_first_month)} have no rate.`
        : `No SOCOTECO II rate set yet. Sync SOCOTECO II or set a rate from ${m.fmtMonth(life.unrated_first_month)} forward.`;
      hint.append(el('span', msg));
      if (canEdit) hint.append(linkBtn(`Set ${m.fmtMonth(life.unrated_first_month)} rate`, () => openRateForm(life.unrated_first_month, cur.rate)));
    }
    hint.hidden = !life.unrated_first_month;

    const months = sav.months || [];
    $('sl-months').replaceChildren(...(months.length ? months.map((row) => {
      const li = el('li', undefined, 'sl__mrow');
      const head = el('div', undefined, 'sl__mhead');
      head.append(el('strong', m.fmtMonth(row.month)), el('span', hasVal(row.saved_php) ? m.fmtPhp(row.saved_php) : '–', 'sl__mphp'));
      const meta = el('div', undefined, 'sl__mmeta');
      meta.append(el('span', `Solar ${m.fmtKwh(row.self_kwh)}`), el('span', `Grid ${m.fmtKwh(row.grid_import_kwh)}`));
      if (hasVal(row.self_pct)) meta.append(el('span', `${Math.round(row.self_pct)}% solar`));
      meta.append(el('span', hasVal(row.rate) ? `${m.fmtRate(row.rate)}${row.carried ? ' (carried)' : ''}` : 'No rate', row.carried ? 'sl__carried' : ''));
      if (canEdit && !hasVal(row.rate)) meta.append(linkBtn('Set rate', () => openRateForm(row.month)));
      li.append(head, meta);
      return li;
    }) : [el('li', 'No daily self-consumption history yet.', 'sl__empty')]));

    const rates = sav.rates || [];
    $('sl-rates-wrap').hidden = !rates.length;
    $('sl-rates-title').textContent = `SOCOTECO II rate history (${rates.length})`;
    $('sl-rates').replaceChildren(...rates.map((r) => {
      const li = el('li', undefined, 'sl__rrow');
      li.append(el('strong', m.fmtMonth(r.month)), el('span', m.fmtRate(r.php_per_kwh), 'sl__rval'),
        el('span', r.source === 'auto' ? 'auto' : 'manual', 'sl__rtag'));
      if (r.note && r.source !== 'auto') li.append(el('span', r.note, 'sl__rnote'));
      if (canEdit) {
        const acts = el('span', undefined, 'sl__racts');
        acts.append(
          linkBtn('Edit', () => openRateForm(r.month, r.php_per_kwh, r.source === 'auto' ? '' : r.note)),
          linkBtn('Delete', (b) => deleteRate(r.month, b), `Delete rate for ${m.fmtMonth(r.month)}`),
        );
        li.append(acts);
      }
      return li;
    }));
  }

  function brownoutItem(ev) {
    const m = M();
    const li = el('li', undefined, 'sl__brow');
    if (ev.ongoing) li.dataset.ongoing = 'true';
    const top = el('div', undefined, 'sl__btop');
    top.append(el('strong', m.fmtWindow(ev)), el('span', ev.ongoing ? `Active · ${m.fmtDuration(ev.duration_min)}` : m.fmtDuration(ev.duration_min), 'sl__bdur'));
    const stats = el('div', undefined, 'sl__bstats');
    stats.append(el('span', `Battery ${m.fmtSocRange(ev.start_soc, ev.min_soc)}`), el('span', `Peak ${m.fmtWatts(ev.peak_load_w)}`), el('span', `Carried ${m.fmtKwh(ev.backup_kwh)}`));
    if (ev.started) stats.append(linkBtn('View graph', () => window.solarGraphNav && window.solarGraphNav.openDate(ev.started.slice(0, 10))));
    li.append(top, stats);
    return li;
  }

  function renderBrownouts(bo) {
    const m = M();
    const sum = bo.summary || {};
    $('sl-bo-count').textContent = String(sum.total_count || 0);
    $('sl-bo-sub').textContent = (sum.total_count ? [
      sum.active ? 'Brownout active now' : '', `${sum.this_month_count || 0} this mo`,
      `${Number(sum.total_hours || 0).toFixed(1)} h total`, sum.total_backup_kwh ? `${m.fmtKwh(sum.total_backup_kwh)} carried` : '',
    ].filter(Boolean) : ['No outages ≥ 1 min logged']).join(' · ');

    if ($('sl-bo-since')) $('sl-bo-since').textContent = bo.tracking_since ? `Since ${m.fmtDate(bo.tracking_since)}` : '';
    const g = m.fmtGlitchSummary(bo.glitches);
    $('sl-glitch-head').textContent = g.headline;
    $('sl-glitch-detail').textContent = g.detail;

    const events = bo.events || [];
    if (!events.length) {
      $('sl-bo-list').replaceChildren(el('li', 'No SOCOTECO II brownouts (≥ 1 min) recorded yet.', 'sl__empty'));
      $('sl-bo-older').hidden = true;
      return;
    }
    $('sl-bo-list').replaceChildren(...events.slice(0, VISIBLE_BROWNOUTS).map(brownoutItem));
    const rest = events.slice(VISIBLE_BROWNOUTS);
    $('sl-bo-older').hidden = !rest.length;
    if (rest.length) {
      $('sl-bo-older-title').textContent = `Older brownouts (${rest.length})`;
      $('sl-bo-older-list').replaceChildren(...rest.map(brownoutItem));
    }
  }

  function render(data) {
    lastData = data;
    const m = M();
    const cur = (data.savings && data.savings.current_month) || {};
    const st = $('sl-state');
    if (data.importing) { st.textContent = 'Importing past solar history…'; st.dataset.level = 'warn'; }
    else if (hasVal(cur.rate)) {
      st.textContent = `SOCOTECO II ${m.fmtRate(cur.rate)}${cur.carried ? ` (from ${m.fmtMonth(cur.rate_month)})` : ''}`;
      st.dataset.level = 'ok';
    } else { st.textContent = 'No SOCOTECO II rate set'; st.dataset.level = 'warn'; }
    const canEdit = Boolean(data.can_edit);
    if ($('sl-admin-bar')) $('sl-admin-bar').hidden = !canEdit;
    $('sl-rate-open').hidden = !canEdit;
    if ($('sl-rate-sync')) $('sl-rate-sync').hidden = !canEdit;
    if ($('sl-cloud-sync')) $('sl-cloud-sync').hidden = !canEdit;
    if (!canEdit) closeRateForm();
    renderSavings(data.savings || {}, canEdit);
    if (window.solarRoi) window.solarRoi.render(data.roi, canEdit, load);
    renderBrownouts(data.brownouts || {});
  }

  async function load() {
    const card = $('solar-ledger');
    try {
      render(await api('/api/solar/ledger'));
      card.dataset.state = 'ready';
      loaded = true;
    } catch (e) {
      card.dataset.state = loaded ? 'stale' : 'error';
      $('sl-state').textContent = loaded ? 'Could not refresh. Showing last reading.' : `Ledger could not be loaded: ${e.message}`;
      $('sl-state').dataset.level = 'warn';
    }
  }

  async function saveRate(ev) {
    ev.preventDefault();
    const btn = $('sl-rate-save');
    btn.disabled = true;
    $('sl-rate-err').textContent = '';
    try {
      await api('/api/solar/rates', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ month: $('sl-rate-month').value, php_per_kwh: parseFloat($('sl-rate-val').value), note: $('sl-rate-note').value }),
      });
      closeRateForm();
      await load();
    } catch (e) { $('sl-rate-err').textContent = e.message; }
    finally { btn.disabled = false; }
  }

  async function runSync(btn, url, label, fmt) {
    const msg = $('sl-sync-msg');
    btn.disabled = true;
    msg.textContent = label;
    msg.dataset.level = '';
    try {
      msg.textContent = fmt(await api(url, { method: 'POST' }));
      await load();
    } catch (e) { msg.textContent = `Sync failed: ${e.message}`; msg.dataset.level = 'warn'; }
    finally { btn.disabled = false; }
  }

  async function deleteRate(month, btn) {
    if (!window.confirm(`Delete the SOCOTECO II rate for ${M().fmtMonth(month)}?`)) return;
    btn.disabled = true;
    try { await api(`/api/solar/rates/${encodeURIComponent(month)}`, { method: 'DELETE' }); await load(); }
    catch (e) { btn.disabled = false; window.alert(`Not deleted: ${e.message}`); }
  }

  document.addEventListener('DOMContentLoaded', () => {
    if (!$('solar-ledger')) return;
    $('sl-rate-open').onclick = () => {
      if ($('sl-rate-form').hidden) {
        const cur = lastData && lastData.savings && lastData.savings.current_month;
        openRateForm(cur ? cur.month : null, cur ? cur.rate : null);
      } else closeRateForm();
    };
    if ($('sl-rate-sync')) $('sl-rate-sync').onclick = () => runSync($('sl-rate-sync'), '/api/solar/rates/sync', 'Syncing SOCOTECO II…', (r) => M().fmtSyncResult(r));
    if ($('sl-cloud-sync')) $('sl-cloud-sync').onclick = () => runSync($('sl-cloud-sync'), '/api/solar/cloud/sync', 'Syncing GoodWe cloud…', (r) => M().fmtCloudSyncResult(r));
    $('sl-rate-cancel').onclick = closeRateForm;
    $('sl-rate-form').onsubmit = saveRate;
    new MutationObserver(() => { if (visible()) load(); }).observe($('solar-tab'), { attributes: true, attributeFilter: ['class'] });
    setInterval(() => { if (visible()) load(); }, REFRESH_MS);
    if (visible()) load();
  });
})();
