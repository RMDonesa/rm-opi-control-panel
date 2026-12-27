/* Solar Savings & Brownout Ledger: pure formatting helpers (no DOM). Used by solar_ledger.js and node tests. */
(function (root) {
  'use strict';
  const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  const GLITCH_SHORT = { 'inv:14': 'Phase', 'inv:17': 'Voltage', 'inv:29': 'Frequency' };

  function comma(num, decimals) {
    const fixed = Number(num).toFixed(decimals);
    const parts = fixed.split('.');
    parts[0] = parts[0].replace(/\B(?=(\d{3})+(?!\d))/g, ',');
    return parts.join('.');
  }

  function fmtPhp(val) {
    if (val === null || val === undefined || Number.isNaN(Number(val))) return '–';
    const n = Number(val);
    const dec = Math.abs(n) < 100 ? 2 : 0;
    return `${n < 0 ? '-' : ''}₱${comma(Math.abs(n), dec)}`;
  }

  function fmtRate(val) {
    if (val === null || val === undefined || Number.isNaN(Number(val))) return 'No rate';
    const n = Number(val);
    const s = n.toFixed(4).replace(/0+$/, '').replace(/\.$/, '');
    const dec = s.includes('.') ? Math.max(2, s.split('.')[1].length) : 2;
    return `₱${n.toFixed(dec)}/kWh`;
  }

  function fmtKwh(val) {
    if (val === null || val === undefined || Number.isNaN(Number(val))) return '–';
    const n = Number(val);
    const dec = n > 0 && n < 1 ? 2 : 1;
    return `${comma(n, dec)} kWh`;
  }

  function fmtWatts(val) {
    if (val === null || val === undefined || Number.isNaN(Number(val))) return '–';
    return `${comma(Math.round(Number(val)), 0)} W`;
  }

  function fmtMonth(ym) {
    const m = /^(\d{4})-(\d{2})$/.exec(String(ym || ''));
    if (!m) return String(ym || '');
    const name = MONTHS[Number(m[2]) - 1];
    return name ? `${name} ${m[1]}` : ym;
  }

  function fmtDate(iso) {
    const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(iso || ''));
    if (!m) return String(iso || '');
    const name = MONTHS[Number(m[2]) - 1];
    return name ? `${name} ${Number(m[3])}, ${m[1]}` : iso;
  }

  function fmtDuration(mins) {
    const n = Math.max(1, Math.round(Number(mins) || 0));
    if (n < 60) return `${n} min`;
    const h = Math.floor(n / 60);
    const r = n % 60;
    return r ? `${h}h ${String(r).padStart(2, '0')}m` : `${h}h`;
  }

  function fmtStamp(stamp, sameDayAs) {
    const m = /^(\d{4})-(\d{2})-(\d{2}) (\d{2}):(\d{2})$/.exec(String(stamp || ''));
    if (!m) return String(stamp || '');
    const mon = MONTHS[Number(m[2]) - 1] || m[2];
    const day = Number(m[3]);
    const h24 = Number(m[4]);
    const ampm = h24 >= 12 ? 'PM' : 'AM';
    const h12 = h24 % 12 || 12;
    const t = `${h12}:${m[5]} ${ampm}`;
    const datePart = `${m[1]}-${m[2]}-${m[3]}`;
    if (sameDayAs && sameDayAs.slice(0, 10) === datePart) return t;
    return `${mon} ${day}, ${t}`;
  }

  function fmtWindow(ev) {
    if (!ev || !ev.started) return '';
    if (ev.ongoing || !ev.ended) return `Ongoing since ${fmtStamp(ev.started)}`;
    return `${fmtStamp(ev.started)} – ${fmtStamp(ev.ended, ev.started)}`;
  }

  function fmtSocRange(startSoc, minSoc) {
    const hasStart = startSoc !== null && startSoc !== undefined;
    const hasMin = minSoc !== null && minSoc !== undefined;
    if (!hasStart && !hasMin) return '–';
    if (hasStart && hasMin) {
      const a = Math.round(Number(startSoc));
      const b = Math.round(Number(minSoc));
      return a === b ? `${a}%` : `${a}% → ${b}% min`;
    }
    return `${Math.round(Number(hasStart ? startSoc : minSoc))}%`;
  }

  function fmtGlitchSummary(glitches) {
    if (!glitches || !glitches.total) {
      return { headline: 'Glitches: 0', detail: 'No brief voltage or frequency glitches recorded.' };
    }
    const mo = glitches.this_month ? ` (${glitches.this_month} this mo)` : '';
    const parts = (glitches.by_code || [])
      .filter((c) => c.count > 0)
      .map((c) => `${GLITCH_SHORT[c.code] || c.label} ${c.count}`);
    const last = glitches.last_at ? ` · last ${fmtStamp(glitches.last_at)}` : '';
    return {
      headline: `Glitches: ${glitches.total}${mo}`,
      detail: (parts.length ? parts.join(' · ') : 'Brief grid voltage/frequency dips') + last,
    };
  }

  function fmtSyncResult(res) {
    if (!res) return '';
    const latest = res.latest ? ` · latest ${fmtMonth(res.latest.month)} (${fmtRate(res.latest.php_per_kwh)})` : '';
    const kept = res.skipped_manual ? ` · kept ${res.skipped_manual} manual` : '';
    return `Synced ${res.saved} of ${res.fetched} months${latest}${kept}`;
  }

  function fmtCloudSyncResult(res) {
    if (!res) return '';
    const since = res.since ? ` since ${fmtDate(res.since)}` : '';
    const daily = res.daily_filled ? ` · +${res.daily_filled} daily filled` : '';
    return `GoodWe cloud synced${since}: +${res.alarms_added || 0} alarms, ${res.cloud_days || 0} archive days${daily}`;
  }

  const api = {
    comma, fmtPhp, fmtRate, fmtKwh, fmtWatts, fmtMonth, fmtDate,
    fmtDuration, fmtStamp, fmtWindow, fmtSocRange, fmtGlitchSummary, fmtSyncResult, fmtCloudSyncResult,
  };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.solarLedgerModel = api;
})(typeof window !== 'undefined' ? window : globalThis);
