"""Fetch monthly Residential effective rates (PHP/kWh) from SOCOTECO II (socoteco2.com)."""
import difflib
import json
import re
import urllib.error
import urllib.request
from datetime import datetime
from html.parser import HTMLParser

from solar_ledger import validate_month, validate_rate

AJAX_URL = (
    "https://www.socoteco2.com/wp-admin/admin-ajax.php"
    "?action=alm_get_posts&post_type=effective-rates&posts_per_page={years}&page=0&offset=0&order=DESC&orderby=date"
)
ARCHIVE_URL = "https://www.socoteco2.com/effective-rates/"
USER_AGENT = "RM-OPi-Control-Panel/1.0"
AUTO_NOTE = "SOCOTECO II (auto)"
TIMEOUT_SECS = 15

MONTH_NAMES = {
    "jan": 1, "january": 1, "feb": 2, "february": 2, "mar": 3, "march": 3,
    "apr": 4, "april": 4, "may": 5, "jun": 6, "june": 6, "jul": 7, "july": 7,
    "aug": 8, "august": 8, "sep": 9, "sept": 9, "september": 9,
    "oct": 10, "october": 10, "nov": 11, "november": 11, "dec": 12, "december": 12,
}
MONTH_CELL_RE = re.compile(r"([A-Za-z]+)\.?\s+(\d{4})")
RATE_NUM_RE = re.compile(r"(\d+(?:\.\d+)?)")


class SocotecoFetchError(Exception):
    """Could not fetch or parse SOCOTECO II rates."""


class _RateTableParser(HTMLParser):
    """Extract (month_text, residential_text) pairs from SOCOTECO II effective-rate tables."""

    def __init__(self):
        super().__init__()
        self.rows = []
        self._in_tr = False
        self._cell_key = None
        self._buf = []
        self._row = {}

    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        if tag == "tr":
            self._in_tr, self._row = True, {}
        elif tag == "td" and self._in_tr:
            title = dict((k.lower(), v or "") for k, v in attrs).get("data-title", "").strip().lower()
            if title in ("month", "residential"):
                self._cell_key, self._buf = title, []

    def handle_data(self, data):
        if self._cell_key is not None:
            self._buf.append(data)

    def handle_endtag(self, tag):
        tag = tag.lower()
        if tag == "td" and self._cell_key is not None:
            self._row[self._cell_key] = "".join(self._buf).strip()
            self._cell_key, self._buf = None, []
        elif tag == "tr" and self._in_tr:
            self._in_tr = False
            if "month" in self._row and "residential" in self._row:
                self.rows.append((self._row["month"], self._row["residential"]))


FULL_MONTHS = ("january", "february", "march", "april", "may", "june",
               "july", "august", "september", "october", "november", "december")


def parse_month_label(text):
    """'December 2026', 'Dec 2026', or minor typo like 'Apirl 2025' -> 'YYYY-MM', else None."""
    m = MONTH_CELL_RE.search(str(text or ""))
    if not m:
        return None
    word = m.group(1).lower()
    mon = MONTH_NAMES.get(word)
    if not mon and len(word) >= 4:
        hit = difflib.get_close_matches(word, FULL_MONTHS, n=1, cutoff=0.75)
        mon = MONTH_NAMES[hit[0]] if hit else None
    return validate_month(f"{m.group(2)}-{mon:02d}") if mon else None


def parse_rate_cell(text):
    """'11.6799/kwh' or '9.4278kwh' -> 11.6799, else None."""
    m = RATE_NUM_RE.search(str(text or "").replace(",", ""))
    return validate_rate(m.group(1)) if m else None


def parse_rates_html(html):
    """Parse SOCOTECO II effective-rate HTML tables into [{'month', 'php_per_kwh', 'note'}], oldest first."""
    parser = _RateTableParser()
    parser.feed(str(html or ""))
    by_month = {}
    for month_txt, res_txt in parser.rows:
        month = parse_month_label(month_txt)
        rate = parse_rate_cell(res_txt)
        if month and rate is not None and month not in by_month:
            by_month[month] = rate
    return [{"month": m, "php_per_kwh": by_month[m], "note": AUTO_NOTE} for m in sorted(by_month)]


def _http_get(url, timeout=TIMEOUT_SECS):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json,text/html"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read().decode("utf-8", errors="replace")
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise SocotecoFetchError(f"Could not reach socoteco2.com: {exc}") from exc


def fetch_rates(years=3, get_url=_http_get):
    """Fetch recent years of SOCOTECO II Residential rates (Ajax Load More first, archive page fallback)."""
    last_err = None
    try:
        payload = json.loads(get_url(AJAX_URL.format(years=max(1, int(years)))))
        rates = parse_rates_html(payload.get("html", "") if isinstance(payload, dict) else "")
        if rates:
            return rates
    except (SocotecoFetchError, ValueError, TypeError) as exc:
        last_err = exc
    try:
        rates = parse_rates_html(get_url(ARCHIVE_URL))
        if rates:
            return rates
    except SocotecoFetchError as exc:
        last_err = exc
    raise SocotecoFetchError(str(last_err) if last_err else "No Residential rates found on socoteco2.com")


def sync_rates(store, fetcher=None, now=datetime.now):
    """Fetch SOCOTECO II rates and upsert auto months without overwriting manual overrides."""
    rates = (fetcher or fetch_rates)()
    if not rates:
        raise SocotecoFetchError("No Residential rates found on socoteco2.com")
    saved, skipped = store.upsert_auto_rates([(r["month"], r["php_per_kwh"], r["note"]) for r in rates])
    stamp = now().isoformat(timespec="minutes")
    store.meta("socoteco_rates_synced", stamp)
    return {
        "fetched": len(rates),
        "saved": saved,
        "skipped_manual": skipped,
        "latest": rates[-1],
        "synced_at": stamp,
    }
