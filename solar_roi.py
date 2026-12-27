"""Dual Solar ROI & payback math: (1) vs current usage (actual solar value) and (2) vs pre-solar old bill."""
import calendar
import json
from datetime import date, datetime, timedelta

DEFAULT_ROI = {
    "initial_capex_php": 395000.0,
    "extra_capex_php": 124000.0,
    "baseline_monthly_php": 6500.0,
}
MAX_CAPEX_PHP = 50_000_000.0
MAX_BASELINE_PHP = 1_000_000.0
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
    base = _clean_num(body.get("baseline_monthly_php"), 0.0, MAX_BASELINE_PHP)
    if base is None:
        return None, "Pre-solar monthly bill baseline must be greater than 0"
    return {
        "initial_capex_php": init,
        "extra_capex_php": extra,
        "baseline_monthly_php": base,
    }, None


def load_roi_config(store):
    """Load saved ROI settings from store.meta('roi_config'), falling back to DEFAULT_ROI."""
    raw = store.meta("roi_config") if store else None
    cfg = dict(DEFAULT_ROI)
    if raw:
        try:
            parsed = json.loads(raw)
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
        "baseline_monthly_php": cfg["baseline_monthly_php"],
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
    return {
        "saved_php": saved, "remaining_php": remaining, "pct": pct, "paid_back": paid_back,
        "avg_monthly_php": avg_mo, "payback_years": payback_yrs, "breakeven_month": breakeven,
    }


def build_roi(savings, config, today):
    """Compute both ROI tracks from monthly savings rows + CAPEX/baseline config."""
    today = today.date() if isinstance(today, datetime) else today
    if isinstance(today, str):
        today = date.fromisoformat(today)
    capex = round(float(config["initial_capex_php"]) + float(config["extra_capex_php"]), 2)
    base_mo = float(config["baseline_monthly_php"])
    rated = [m for m in (savings.get("months") or []) if m.get("saved_php") is not None and (m.get("days") or 0) > 0]

    eff_months = 0.0
    actual_saved = 0.0
    baseline_total = 0.0
    grid_paid = 0.0
    for m in rated:
        frac = min(1.0, float(m["days"]) / _month_days(m["month"]))
        eff_months += frac
        actual_saved += float(m["saved_php"])
        baseline_total += base_mo * frac
        grid_paid += float(m.get("grid_cost_php") or 0.0)

    cash_saved = baseline_total - grid_paid
    actual = _payback_block(actual_saved, capex, eff_months, today)
    vs_old = _payback_block(cash_saved, capex, eff_months, today)
    vs_old["baseline_total_php"] = round(baseline_total, 2)
    vs_old["grid_paid_php"] = round(grid_paid, 2)

    bonus = None
    if actual["avg_monthly_php"] is not None and vs_old["avg_monthly_php"] is not None:
        bonus = round(actual["avg_monthly_php"] - vs_old["avg_monthly_php"], 2)

    return {
        "config": {
            "initial_capex_php": round(float(config["initial_capex_php"]), 2),
            "extra_capex_php": round(float(config["extra_capex_php"]), 2),
            "total_capex_php": capex,
            "baseline_monthly_php": round(base_mo, 2),
        },
        "eff_months": round(eff_months, 2),
        "actual_usage": actual,
        "vs_old_bill": vs_old,
        "lifestyle_bonus_monthly_php": bonus,
    }
