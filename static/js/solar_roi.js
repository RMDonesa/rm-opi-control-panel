/* Dual Solar ROI & payback UI inside #solar-ledger. Backend: /api/solar/roi in solar_health.py. */
(function (root) {
  'use strict';
  const $ = (id) => (typeof document !== 'undefined' ? document.getElementById(id) : null);
  const hasVal = (v) => v !== null && v !== undefined && !Number.isNaN(Number(v));
  const M = () => (root && root.solarLedgerModel) || (typeof window !== 'undefined' && window.solarLedgerModel);

  function clampPct(pct) {
    const n = Number(pct);
    if (!Number.isFinite(n) || n <= 0) return 0;
    return Math.min(100, Math.round(n * 10) / 10);
  }

  function fmtCapexSummary(cfg, m) {
    if (!cfg) return '';
    const extra = Number(cfg.extra_capex_php || 0);
    if (extra > 0) return `Investment ${m.fmtPhp(cfg.total_capex_php)} (${m.fmtPhp(cfg.initial_capex_php)} + ${m.fmtPhp(extra)})`;
    return `Investment ${m.fmtPhp(cfg.total_capex_php)}`;
  }

  function fmtOldTitle(cfg, m) {
    if (!cfg || !hasVal(cfg.baseline_kwh_month)) return 'ROI vs old bill';
    const kwh = m.comma(Math.round(Number(cfg.baseline_kwh_month)), 0);
    const boost = Number(cfg.summer_boost_pct || 0);
    const season = boost > 0 ? ` · +${Math.round(boost)}% summer` : ' flat';
    return `ROI vs old bill (${kwh} kWh/mo${season})`;
  }

  function fmtPaybackLine(block, m) {
    if (!block) return '–';
    const avg = hasVal(block.avg_monthly_php) ? ` · avg ${m.fmtPhp(block.avg_monthly_php)}/mo` : '';
    if (block.paid_back) {
      const yrs = hasVal(block.payback_years) ? ` in ${Number(block.payback_years).toFixed(1)} yrs` : '';
      return `Paid back${yrs}${avg}`;
    }
    if (hasVal(block.payback_years)) {
      const est = block.breakeven_month ? ` (est. ${m.fmtMonth(block.breakeven_month)})` : '';
      return `~${Number(block.payback_years).toFixed(1)} yrs payback${est}${avg}`;
    }
    if (block.below_baseline || (hasVal(block.avg_monthly_php) && Number(block.avg_monthly_php) <= 0)) {
      return hasVal(block.avg_monthly_php)
        ? `Avg ${m.fmtPhp(block.avg_monthly_php)}/mo · grid bill exceeds baseline`
        : 'Grid usage currently exceeds baseline';
    }
    return 'Need 3+ rated days for payback estimate';
  }

  function fmtBonusText(roi, m) {
    if (!roi || !hasVal(roi.lifestyle_bonus_monthly_php) || Number(roi.lifestyle_bonus_monthly_php) <= 0) return '';
    const avgBase = roi.vs_old_bill && hasVal(roi.vs_old_bill.avg_baseline_monthly_php)
      ? ` (avg ${m.fmtPhp(roi.vs_old_bill.avg_baseline_monthly_php)}/mo est. old bill)` : '';
    return `Extra comfort from solar: +${m.fmtPhp(roi.lifestyle_bonus_monthly_php)}/mo of added AC & house usage beyond your pre-solar baseline${avgBase}.`;
  }

  let lastRoi = null;
  let reloadLedger = null;
  let bound = false;

  function setBar(id, pct) {
    const el = $(id);
    if (el && el.style) el.style.width = `${clampPct(pct)}%`;
  }

  function closeForm() {
    if ($('sl-roi-form')) $('sl-roi-form').hidden = true;
    if ($('sl-roi-open')) $('sl-roi-open').setAttribute('aria-expanded', 'false');
    if ($('sl-roi-err')) $('sl-roi-err').textContent = '';
  }

  function openForm() {
    const cfg = (lastRoi && lastRoi.config) || {};
    $('sl-roi-form').hidden = false;
    $('sl-roi-open').setAttribute('aria-expanded', 'true');
    $('sl-roi-init').value = hasVal(cfg.initial_capex_php) ? String(cfg.initial_capex_php) : '';
    $('sl-roi-extra').value = hasVal(cfg.extra_capex_php) ? String(cfg.extra_capex_php) : '0';
    $('sl-roi-kwh').value = hasVal(cfg.baseline_kwh_month) ? String(cfg.baseline_kwh_month) : '';
    $('sl-roi-boost').value = hasVal(cfg.summer_boost_pct) ? String(cfg.summer_boost_pct) : '0';
    $('sl-roi-err').textContent = '';
    $('sl-roi-init').focus();
  }

  async function saveForm(ev) {
    ev.preventDefault();
    const btn = $('sl-roi-save');
    btn.disabled = true;
    $('sl-roi-err').textContent = '';
    const rawExtra = String($('sl-roi-extra').value || '').trim();
    const rawBoost = String($('sl-roi-boost').value || '').trim();
    const payload = {
      initial_capex_php: parseFloat($('sl-roi-init').value),
      extra_capex_php: rawExtra === '' ? 0 : parseFloat(rawExtra),
      baseline_kwh_month: parseFloat($('sl-roi-kwh').value),
      summer_boost_pct: rawBoost === '' ? 0 : parseFloat(rawBoost),
    };
    try {
      const r = await fetch('/api/solar/roi', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      const data = await r.json().catch(() => ({}));
      if (!r.ok) throw new Error(data.message || `Server error ${r.status}`);
      closeForm();
      if (reloadLedger) await reloadLedger();
    } catch (e) {
      $('sl-roi-err').textContent = e.message;
    } finally {
      btn.disabled = false;
    }
  }

  function bindOnce() {
    if (bound || !$('sl-roi-form')) return;
    bound = true;
    if ($('sl-roi-open')) {
      $('sl-roi-open').onclick = () => ($('sl-roi-form').hidden ? openForm() : closeForm());
    }
    if ($('sl-roi-cancel')) $('sl-roi-cancel').onclick = closeForm;
    $('sl-roi-form').onsubmit = saveForm;
  }

  function render(roi, canEdit, onSaved) {
    bindOnce();
    lastRoi = roi || null;
    if (onSaved) reloadLedger = onSaved;
    if ($('sl-roi-open')) $('sl-roi-open').hidden = !canEdit;
    if (!canEdit) closeForm();
    const wrap = $('sl-roi');
    if (!wrap) return;
    const m = M();
    if (!roi || !roi.config || !m) {
      wrap.hidden = true;
      return;
    }
    wrap.hidden = false;
    const cfg = roi.config;
    const act = roi.actual_usage || {};
    const old = roi.vs_old_bill || {};
    const showAmt = Boolean(canEdit) && !roi.amounts_hidden && hasVal(cfg.total_capex_php);
    if (wrap.dataset) wrap.dataset.mode = showAmt ? 'full' : 'summary';

    if ($('sl-roi-capex')) {
      $('sl-roi-capex').textContent = showAmt ? fmtCapexSummary(cfg, m) : '';
      $('sl-roi-capex').hidden = !showAmt;
    }

    $('sl-roi-act-pct').textContent = `${Number(act.pct || 0).toFixed(1)}%`;
    setBar('sl-roi-act-bar', act.pct);
    $('sl-roi-act-val').hidden = !showAmt;
    $('sl-roi-act-val').textContent = showAmt ? `${m.fmtPhp(act.saved_php)} of ${m.fmtPhp(cfg.total_capex_php)}` : '';
    $('sl-roi-act-payback').textContent = fmtPaybackLine(act, m);
    $('sl-roi-act-note').textContent = showAmt
      ? (act.paid_back ? 'Full solar value powering today\'s expanded load' : `${m.fmtPhp(act.remaining_php)} left · full solar value on current usage`)
      : 'Based on current solar usage';

    $('sl-roi-old-title').textContent = fmtOldTitle(cfg, m);
    $('sl-roi-old-pct').textContent = `${Number(old.pct || 0).toFixed(1)}%`;
    setBar('sl-roi-old-bar', old.pct);
    $('sl-roi-old-val').hidden = !showAmt;
    $('sl-roi-old-val').textContent = showAmt ? `${m.fmtPhp(old.saved_php)} of ${m.fmtPhp(cfg.total_capex_php)}` : '';
    $('sl-roi-old-payback').textContent = fmtPaybackLine(old, m);
    $('sl-roi-old-note').textContent = showAmt
      ? (hasVal(old.baseline_total_php) && Number(old.baseline_total_php) > 0
        ? `Est. ${m.fmtPhp(old.baseline_total_php)} old bills (${m.fmtKwh(old.baseline_total_kwh)} at monthly rates) − ${m.fmtPhp(old.grid_paid_php)} grid paid`
        : 'Waiting for rated solar history')
      : 'Compared against pre-solar monthly usage';

    const bonus = showAmt ? fmtBonusText(roi, m) : '';
    $('sl-roi-bonus').textContent = bonus;
    $('sl-roi-bonus').hidden = !bonus;
  }

  const api = { clampPct, fmtCapexSummary, fmtOldTitle, fmtPaybackLine, fmtBonusText, render };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.solarRoi = api;
})(typeof window !== 'undefined' ? window : globalThis);
