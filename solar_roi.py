"""Dual Solar ROI & payback math: (1) vs current usage (actual solar value) and (2) vs seasonal pre-solar kWh."""
import calendar
import json
from datetime import date, datetime, timedelta

DEFAULT_ROI = {
    "initial_capex_php": 395000.0,
    "extra_capex_php": 124000.0,
    "baseline_kwh_month": 634.0,  # Combined Jan pre-solar bills: 352 kWh (main) + 282 kWh (secondary)
    "summer_boost_pct": 15.0,     # Mar-May hot dry season (+15%); Jun-Nov gets 1/3 (+5%); Dec-Feb 0%
}
MAX_CAPEX_PHP = 50_000_000.0
MAX_BASELINE_KWH = 50_000.0
MAX_SUMMER_BOOST_PCT = 100.0
COOL_MONTHS = frozenset((12, 1, 2))
SUMMER_MONTHS = frozenset((3, 4, 5))
DAYS_PER_MONTH = 30.4375
MIN_EFF_MONTHS = 0.1  # ~3 days before estimating payback years


def _clean_num(val, lo, hi, allow_zero=False):
    try:
        n = float(val)
    except (TypeError, ValueError):
        return None
    if not (n == n):  # NaN check
        return None
    ok = (lo <= n <= hi) if allow_zero else (lo < n <= hi)
    return round(n, 2) if ok else None


def seasonal_multiplier(ym, summer_boost_pct):
    """GenSan seasonal load factor for 'YYYY-MM': Dec-Feb 1.0, Mar-May 1+boost, Jun-Nov 1+boost/3."""
    boost = float(summer_boost_pct or 0.0) / 100.0
    try:
        m = int(str(ym)[5:7])
    except (TypeError, ValueError):
        return 1.0
    if m in COOL_MONTHS:
        return 1.0
    if m in SUMMER_MONTHS:
        return 1.0 + boost
    return 1.0 + boost / 3.0


def validate_roi_config(body):
    """Validate incoming ROI settings dict. Returns (clean_dict, error_message)."""
    body = body if isinstance(body, dict) else {}
    init = _clean_num(body.get("initial_capex_php"), 0.0, MAX_CAPEX_PHP)
    if init is None:
        return None, "Initial solar CAPEX must be greater than 0"
    raw_extra = body.get("extra_capex_php", 0)
    extra = _clean_num(0.0 if raw_extra in (None, "") else raw_extra, 0.0, MAX_CAPEX_PHP, allow_zero=True)
    if extra is None:
        return None, "Additional upgrades / battery cost must be 0 or greater"
    base_kwh = _clean_num(body.get("baseline_kwh_month"), 0.0, MAX_BASELINE_KWH)
    if base_kwh is None:
        return None, "Pre-solar base usage (kWh/mo) must be greater than 0"
    raw_boost = body.get("summer_boost_pct", DEFAULT_ROI["summer_boost_pct"])
    boost = _clean_num(0.0 if raw_boost in (None, "") else raw_boost, 0.0, MAX_SUMMER_BOOST_PCT, allow_zero=True)
    if boost is None:
        return None, "Summer boost % must be between 0 and 100"
    return {
        "initial_capex_php": init,
        "extra_capex_php": extra,
        "baseline_kwh_month": base_kwh,
        "summer_boost_pct": boost,
    }, None


def load_roi_config(store):
    """Load saved ROI settings from store.meta('roi_config'), upgrading legacy PHP-only configs cleanly."""
    raw = store.meta("roi_config") if store else None
    cfg = dict(DEFAULT_ROI)
    if raw:
        try:
            parsed = json.loads(raw)
            if isinstance(parsed, dict):
                # Preserve saved CAPEX if migrating from an earlier PHP-only config without baseline_kwh_month.
                if "baseline_kwh_month" not in parsed:
                    parsed = {**parsed, "baseline_kwh_month": DEFAULT_ROI["baseline_kwh_month"],
                              "summer_boost_pct": DEFAULT_ROI["summer_boost_pct"]}
                clean, err = validate_roi_config(parsed)
                if not err:
                    cfg = clean
        except (TypeError, ValueError):
            pass
    cfg["total_capex_php"] = round(cfg["initial_capex_php"] + cfg["extra_capex_php"], 2)
    return cfg


def save_roi_config(store, cfg):
    """Persist validated ROI settings into solar_metrics.db meta table."""
    payload = {
        "initial_capex_php": cfg["initial_capex_php"],
        "extra_capex_php": cfg["extra_capex_php"],
        "baseline_kwh_month": cfg["baseline_kwh_month"],
        "summer_boost_pct": cfg["summer_boost_pct"],
    }
    store.meta("roi_config", json.dumps(payload))
    return {**payload, "total_capex_php": round(payload["initial_capex_php"] + payload["extra_capex_php"], 2)}


def _month_days(ym):
    try:
        y, m = int(ym[:4]), int(ym[5:7])
        return calendar.monthrange(y, m)[1]
    except (TypeError, ValueError):
        return 30


def _payback_block(saved_php, capex, eff_months, today):
    saved = round(saved_php, 2)
    remaining = round(max(0.0, capex - saved), 2)
    pct = round(max(0.0, saved) / capex * 100.0, 1) if capex > 0 else 0.0
    paid_back = capex > 0 and saved >= capex
    if eff_months < MIN_EFF_MONTHS:
        return {
            "saved_php": saved, "remaining_php": remaining, "pct": pct, "paid_back": paid_back,
            "avg_monthly_php": None, "payback_years": None, "breakeven_month": None,
        }
    avg_mo = round(saved / eff_months, 2)
    if paid_back:
        payback_yrs, breakeven = round(eff_months / 12.0, 1), today.strftime("%Y-%m")
    elif avg_mo > 0:
        payback_yrs = round(capex / (avg_mo * 12.0), 1)
        rem_months = remaining / avg_mo
        breakeven = (today + timedelta(days=round(rem_months * DAYS_PER_MONTH))).strftime("%Y-%m") if rem_months <= 1200 else None
    else:
        payback_yrs, breakeven = None, None
    out = {
        "saved_php": saved, "remaining_php": remaining, "pct": pct, "paid_back": paid_back,
        "avg_monthly_php": avg_mo, "payback_years": payback_yrs, "breakeven_month": breakeven,
    }
    if not paid_back and avg_mo <= 0:
        out["below_baseline"] = True
    return out


def build_roi(savings, config, today):
    """Compute both ROI tracks from monthly savings rows + CAPEX and seasonal kWh baseline config."""
    today = today.date() if isinstance(today, datetime) else today
    if isinstance(today, str):
        today = date.fromisoformat(today)
    capex = round(float(config["initial_capex_php"]) + float(config["extra_capex_php"]), 2)
    base_kwh_mo = float(config["baseline_kwh_month"])
    boost_pct = float(config.get("summer_boost_pct", 0.0))
    rated = [
        m for m in (savings.get("months") or [])
        if m.get("saved_php") is not None and m.get("rate") is not None and (m.get("days") or 0) > 0
    ]

    eff_months = 0.0
    actual_saved = 0.0
    baseline_kwh_total = 0.0
    baseline_total = 0.0
    grid_paid = 0.0
    for m in rated:
        frac = min(1.0, float(m["days"]) / _month_days(m["month"]))
        m_base_kwh = base_kwh_mo * seasonal_multiplier(m["month"], boost_pct) * frac
        eff_months += frac
        actual_saved += float(m["saved_php"])
        baseline_kwh_total += m_base_kwh
        baseline_total += m_base_kwh * float(m["rate"])
        grid_paid += float(m.get("grid_cost_php") or 0.0)

    cash_saved = baseline_total - grid_paid
    actual = _payback_block(actual_saved, capex, eff_months, today)
    vs_old = _payback_block(cash_saved, capex, eff_months, today)
    vs_old["baseline_total_php"] = round(baseline_total, 2)
    vs_old["baseline_total_kwh"] = round(baseline_kwh_total, 1)
    vs_old["avg_baseline_monthly_php"] = round(baseline_total / eff_months, 2) if eff_months >= MIN_EFF_MONTHS else None
    vs_old["grid_paid_php"] = round(grid_paid, 2)

    bonus = None
    if actual["avg_monthly_php"] is not None and vs_old["avg_monthly_php"] is not None:
        bonus = round(actual["avg_monthly_php"] - vs_old["avg_monthly_php"], 2)

    return {
        "config": {
            "initial_capex_php": round(float(config["initial_capex_php"]), 2),
            "extra_capex_php": round(float(config["extra_capex_php"]), 2),
            "total_capex_php": capex,
            "baseline_kwh_month": round(base_kwh_mo, 2),
            "summer_boost_pct": round(boost_pct, 2),
        },
        "eff_months": round(eff_months, 2),
        "actual_usage": actual,
        "vs_old_bill": vs_old,
        "lifestyle_bonus_monthly_php": bonus,
    }


def redact_for_member(roi):
    """Strip CAPEX and peso amounts for non-admin members; keep % progress and payback years only."""
    cfg = roi.get("config") or {}

    def _strip(block):
        out = {k: block.get(k) for k in ("pct", "paid_back", "payback_years", "breakeven_month")}
        if block.get("below_baseline"):
            out["below_baseline"] = True
        return out

    return {
        "amounts_hidden": True,
        "config": {
            "baseline_kwh_month": cfg.get("baseline_kwh_month"),
            "summer_boost_pct": cfg.get("summer_boost_pct"),
        },
        "eff_months": roi.get("eff_months"),
        "actual_usage": _strip(roi.get("actual_usage") or {}),
        "vs_old_bill": _strip(roi.get("vs_old_bill") or {}),
        "lifestyle_bonus_monthly_php": None,
    }
