const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const m = require('../static/js/solar_ledger_model.js');
const roiMod = require('../static/js/solar_roi.js');

const ROI_SRC = fs.readFileSync(path.join(__dirname, '..', 'static', 'js', 'solar_roi.js'), 'utf8');

function makeNode(tag) {
  return {
    tagName: tag.toUpperCase(),
    textContent: '',
    value: '',
    hidden: false,
    disabled: false,
    dataset: {},
    style: {},
    attrs: {},
    setAttribute(k, v) { this.attrs[k] = String(v); },
    focus() { this.focused = true; },
  };
}

function mountRoi(fetchImpl) {
  const ids = [
    'sl-roi', 'sl-roi-capex', 'sl-roi-act-pct', 'sl-roi-act-bar', 'sl-roi-act-val', 'sl-roi-act-payback', 'sl-roi-act-note',
    'sl-roi-old-title', 'sl-roi-old-pct', 'sl-roi-old-bar', 'sl-roi-old-val', 'sl-roi-old-payback', 'sl-roi-old-note',
    'sl-roi-bonus', 'sl-roi-open', 'sl-roi-form', 'sl-roi-init', 'sl-roi-extra', 'sl-roi-kwh', 'sl-roi-boost',
    'sl-roi-err', 'sl-roi-save', 'sl-roi-cancel',
  ];
  const nodes = Object.fromEntries(ids.map((id) => [id, makeNode('div')]));
  nodes['sl-roi'].hidden = true;
  nodes['sl-roi-form'].hidden = true;
  const ctx = {
    window: { solarLedgerModel: m },
    document: { getElementById: (id) => nodes[id] || null },
    fetch: fetchImpl,
    Math, Number, String, Boolean, JSON, Error, Object, parseFloat,
  };
  vm.runInNewContext(ROI_SRC, ctx);
  return { nodes, solarRoi: ctx.window.solarRoi };
}

const SAMPLE_ROI = {
  config: {
    initial_capex_php: 395000, extra_capex_php: 124000, total_capex_php: 519000,
    baseline_kwh_month: 634, summer_boost_pct: 15,
  },
  eff_months: 8.34,
  actual_usage: {
    saved_php: 91200, remaining_php: 427800, pct: 17.6, paid_back: false,
    avg_monthly_php: 10935, payback_years: 4.0, breakeven_month: '2030-04',
  },
  vs_old_bill: {
    saved_php: 60400, remaining_php: 458600, pct: 11.6, paid_back: false,
    avg_monthly_php: 7242, payback_years: 6.0, breakeven_month: '2032-05',
    baseline_total_php: 63922, baseline_total_kwh: 5620.4, avg_baseline_monthly_php: 7664, grid_paid_php: 3522,
  },
  lifestyle_bonus_monthly_php: 3693,
};

test('pure ROI helpers format percentages, capex splits, seasonal titles, payback lines, and bonus', () => {
  assert.equal(roiMod.clampPct(-5), 0);
  assert.equal(roiMod.clampPct(17.56), 17.6);
  assert.equal(roiMod.clampPct(132), 100);
  assert.equal(
    roiMod.fmtCapexSummary(SAMPLE_ROI.config, m),
    'Investment ₱519,000 (₱395,000 + ₱124,000)',
  );
  assert.equal(
    roiMod.fmtCapexSummary({ initial_capex_php: 395000, extra_capex_php: 0, total_capex_php: 395000 }, m),
    'Investment ₱395,000',
  );
  assert.equal(roiMod.fmtOldTitle(SAMPLE_ROI.config, m), 'ROI vs old bill (634 kWh/mo · +15% summer)');
  assert.equal(roiMod.fmtOldTitle({ baseline_kwh_month: 634, summer_boost_pct: 0 }, m), 'ROI vs old bill (634 kWh/mo flat)');
  assert.equal(
    roiMod.fmtPaybackLine(SAMPLE_ROI.actual_usage, m),
    '~4.0 yrs payback (est. Apr 2030) · avg ₱10,935/mo',
  );
  assert.equal(
    roiMod.fmtPaybackLine({ paid_back: false, payback_years: 4.0, breakeven_month: '2030-04' }, m),
    '~4.0 yrs payback (est. Apr 2030)',
  );
  assert.equal(
    roiMod.fmtPaybackLine({ paid_back: true, payback_years: 3.6 }, m),
    'Paid back in 3.6 yrs',
  );
  assert.equal(
    roiMod.fmtPaybackLine({ paid_back: false, payback_years: null, below_baseline: true }, m),
    'Grid usage currently exceeds baseline',
  );
  assert.equal(
    roiMod.fmtPaybackLine({ paid_back: true, payback_years: 3.6, avg_monthly_php: 12000 }, m),
    'Paid back in 3.6 yrs · avg ₱12,000/mo',
  );
  assert.equal(
    roiMod.fmtPaybackLine({ paid_back: false, avg_monthly_php: null }, m),
    'Need 3+ rated days for payback estimate',
  );
  assert.match(
    roiMod.fmtPaybackLine({ paid_back: false, avg_monthly_php: -400 }, m),
    /grid bill exceeds baseline/,
  );
  assert.equal(
    roiMod.fmtBonusText(SAMPLE_ROI, m),
    'Extra comfort from solar: +₱3,693/mo of added AC & house usage beyond your pre-solar baseline (avg ₱7,664/mo est. old bill).',
  );
  assert.equal(roiMod.fmtBonusText({ ...SAMPLE_ROI, lifestyle_bonus_monthly_php: 0 }, m), '');
});

test('controller renders dual ROI cards, clamps bars, enforces role visibility, and saves seasonal kWh edits', async () => {
  const calls = [];
  let reloaded = 0;
  const { nodes, solarRoi } = mountRoi(async (url, opts) => {
    calls.push([url, opts]);
    return { ok: true, status: 200, json: async () => ({ status: 'success' }) };
  });

  // Member view: redacted summary (% and payback years only, zero peso amounts anywhere)
  const memberPayload = {
    amounts_hidden: true,
    config: { baseline_kwh_month: 634, summer_boost_pct: 15 },
    eff_months: 8.34,
    actual_usage: { pct: 17.6, paid_back: false, payback_years: 4.0, breakeven_month: '2030-04' },
    vs_old_bill: { pct: 11.6, paid_back: false, payback_years: 6.0, breakeven_month: '2032-05' },
    lifestyle_bonus_monthly_php: null,
  };
  solarRoi.render(memberPayload, false, () => { reloaded += 1; });
  assert.equal(nodes['sl-roi'].hidden, false);
  assert.equal(nodes['sl-roi'].dataset.mode, 'summary');
  assert.equal(nodes['sl-roi-open'].hidden, true);
  assert.equal(nodes['sl-roi-capex'].hidden, true);
  assert.equal(nodes['sl-roi-act-pct'].textContent, '17.6%');
  assert.equal(nodes['sl-roi-act-bar'].style.width, '17.6%');
  assert.equal(nodes['sl-roi-act-val'].hidden, true);
  assert.equal(nodes['sl-roi-act-payback'].textContent, '~4.0 yrs payback (est. Apr 2030)');
  assert.equal(nodes['sl-roi-act-note'].textContent, 'Based on current solar usage');
  assert.equal(nodes['sl-roi-old-title'].textContent, 'ROI vs old bill (634 kWh/mo · +15% summer)');
  assert.equal(nodes['sl-roi-old-pct'].textContent, '11.6%');
  assert.equal(nodes['sl-roi-old-val'].hidden, true);
  assert.equal(nodes['sl-roi-old-payback'].textContent, '~6.0 yrs payback (est. May 2032)');
  assert.equal(nodes['sl-roi-old-note'].textContent, 'Compared against pre-solar monthly usage');
  assert.equal(nodes['sl-roi-bonus'].hidden, true);
  for (const id of ['sl-roi-capex', 'sl-roi-act-val', 'sl-roi-act-payback', 'sl-roi-act-note', 'sl-roi-old-val', 'sl-roi-old-payback', 'sl-roi-old-note', 'sl-roi-bonus']) {
    assert.doesNotMatch(nodes[id].textContent, /₱/);
  }

  // Admin view: full amounts, capex split, and comfort bonus
  solarRoi.render(SAMPLE_ROI, true, () => { reloaded += 1; });
  assert.equal(nodes['sl-roi'].dataset.mode, 'full');
  assert.equal(nodes['sl-roi-open'].hidden, false);
  assert.equal(nodes['sl-roi-capex'].hidden, false);
  assert.equal(nodes['sl-roi-capex'].textContent, 'Investment ₱519,000 (₱395,000 + ₱124,000)');
  assert.equal(nodes['sl-roi-act-val'].hidden, false);
  assert.equal(nodes['sl-roi-act-val'].textContent, '₱91,200 of ₱519,000');
  assert.equal(nodes['sl-roi-old-val'].hidden, false);
  assert.equal(
    nodes['sl-roi-old-note'].textContent,
    'Est. ₱63,922 old bills (5,620.4 kWh at monthly rates) − ₱3,522 grid paid',
  );
  assert.equal(nodes['sl-roi-bonus'].hidden, false);
  assert.match(nodes['sl-roi-bonus'].textContent, /\+₱3,693\/mo/);

  // Paid-back >100% clamps bar width to 100%, hides negative bonus
  solarRoi.render({
    ...SAMPLE_ROI,
    actual_usage: { ...SAMPLE_ROI.actual_usage, pct: 124.5, paid_back: true, remaining_php: 0 },
    lifestyle_bonus_monthly_php: -100,
  }, true, () => { reloaded += 1; });
  assert.equal(nodes['sl-roi-act-bar'].style.width, '100%');
  assert.equal(nodes['sl-roi-bonus'].hidden, true);
  assert.equal(nodes['sl-roi-open'].hidden, false);

  // Admin opens form, clears extra battery & boost, saves -> POST /api/solar/roi + reload
  nodes['sl-roi-open'].onclick();
  assert.equal(nodes['sl-roi-form'].hidden, false);
  assert.equal(nodes['sl-roi-init'].value, '395000');
  assert.equal(nodes['sl-roi-extra'].value, '124000');
  assert.equal(nodes['sl-roi-kwh'].value, '634');
  assert.equal(nodes['sl-roi-boost'].value, '15');
  nodes['sl-roi-extra'].value = '';
  nodes['sl-roi-kwh'].value = '650';
  nodes['sl-roi-boost'].value = '';
  await nodes['sl-roi-form'].onsubmit({ preventDefault() {} });
  assert.equal(calls.length, 1);
  assert.equal(calls[0][0], '/api/solar/roi');
  assert.deepEqual(JSON.parse(calls[0][1].body), {
    initial_capex_php: 395000, extra_capex_php: 0, baseline_kwh_month: 650, summer_boost_pct: 0,
  });
  assert.equal(nodes['sl-roi-form'].hidden, true);
  assert.equal(reloaded, 1);

  // Server validation error keeps form open and shows error text
  const { nodes: errNodes, solarRoi: errRoi } = mountRoi(async () => ({
    ok: false, status: 400, json: async () => ({ message: 'Pre-solar base usage (kWh/mo) must be greater than 0' }),
  }));
  errRoi.render(SAMPLE_ROI, true);
  errNodes['sl-roi-open'].onclick();
  errNodes['sl-roi-kwh'].value = '0';
  await errNodes['sl-roi-form'].onsubmit({ preventDefault() {} });
  assert.equal(errNodes['sl-roi-form'].hidden, false);
  assert.match(errNodes['sl-roi-err'].textContent, /greater than 0/);
});
