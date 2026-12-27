"""SOCOTECO II Residential effective-rate parser, fetcher fallback, and manual-override preservation."""
import json
import os
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import socoteco_rates as sr  # noqa: E402
from solar_store import SolarStore  # noqa: E402

SAMPLE_HTML = """
<article class="effective-rates"><table class="table">
<thead><th>Month</th><th>Residential</th><th>Low Voltage</th><th>High Voltage</th></thead>
<tbody>
<tr><td data-title="Month">January 2026</td><td data-title="Residential">10.7775/kwh</td><td data-title="Low Voltage">10.6856/kwh</td></tr>
<tr><td data-title="Month">April 2024</td><td data-title="Residential">9.4278kwh</td><td data-title="Low Voltage">9.1825/kwh</td></tr>
<tr><td data-title="Month">December 2026</td><td data-title="Residential">11.6799/kwh</td><td data-title="Low Voltage">11.5602/kwh</td></tr>
<tr><td data-title="Month">January 2027</td><td data-title="Residential">TBA</td><td data-title="Low Voltage">-</td></tr>
<tr><td data-title="Month">December 2026</td><td data-title="Residential">99.99/kwh</td></tr>
</tbody></table></article>
"""


class TestSocotecoParser(unittest.TestCase):
    def test_parses_months_and_rates_including_typo_and_skips_tba(self):
        self.assertEqual(sr.parse_month_label("December 2026"), "2026-12")
        self.assertEqual(sr.parse_month_label("Sept. 2025"), "2025-09")
        self.assertEqual(sr.parse_month_label("Apirl 2025"), "2025-04")  # real typo on socoteco2.com
        self.assertIsNone(sr.parse_month_label("Unknown 2026"))
        self.assertEqual(sr.parse_rate_cell("11.6799/kwh"), 11.6799)
        self.assertEqual(sr.parse_rate_cell("9.4278kwh"), 9.4278)
        self.assertEqual(sr.parse_rate_cell("₱12.50 / kWh"), 12.5)
        self.assertIsNone(sr.parse_rate_cell("TBA"))
        self.assertIsNone(sr.parse_rate_cell("0"))

        rows = sr.parse_rates_html(SAMPLE_HTML)
        self.assertEqual(
            [(r["month"], r["php_per_kwh"]) for r in rows],
            [("2024-04", 9.4278), ("2026-01", 10.7775), ("2026-12", 11.6799)],
        )

    def test_fetch_uses_ajax_first_then_falls_back_to_archive_page(self):
        seen = []

        def ok_ajax(url):
            seen.append(url)
            return json.dumps({"html": SAMPLE_HTML})

        got = sr.fetch_rates(years=3, get_url=ok_ajax)
        self.assertEqual(len(got), 3)
        self.assertIn("admin-ajax.php", seen[0])

        seen.clear()

        def fallback(url):
            seen.append(url)
            if "admin-ajax.php" in url:
                raise sr.SocotecoFetchError("timeout")
            return SAMPLE_HTML

        got2 = sr.fetch_rates(years=3, get_url=fallback)
        self.assertEqual(len(got2), 3)
        self.assertEqual(len(seen), 2)
        self.assertEqual(seen[1], sr.ARCHIVE_URL)

        with self.assertRaises(sr.SocotecoFetchError):
            sr.fetch_rates(get_url=lambda _: "<html>empty</html>")


class TestSyncAndMigration(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.dir.name, "m.db")

    def tearDown(self):
        self.dir.cleanup()

    def test_auto_sync_preserves_manual_overrides_and_updates_auto_rows(self):
        # Simulate pre-migration electricity_rates table without `source` column
        with closing(sqlite3.connect(self.db_path)) as db:
            db.execute("CREATE TABLE electricity_rates (month TEXT PRIMARY KEY, php_per_kwh REAL NOT NULL, note TEXT) WITHOUT ROWID")
            db.execute("INSERT INTO electricity_rates VALUES ('2026-12', 12.25, 'My actual bill')")
            db.commit()

        store = SolarStore(self.db_path)
        fetched = [
            {"month": "2026-11", "php_per_kwh": 12.0508, "note": sr.AUTO_NOTE},
            {"month": "2026-12", "php_per_kwh": 11.6799, "note": sr.AUTO_NOTE},
        ]
        res = sr.sync_rates(store, fetcher=lambda: fetched, now=lambda: datetime(2026, 12, 27, 13, 15))
        self.assertEqual((res["fetched"], res["saved"], res["skipped_manual"]), (2, 1, 1))
        self.assertEqual(res["synced_at"], "2026-12-27T13:15")
        self.assertEqual(store.meta("socoteco_rates_synced"), "2026-12-27T13:15")

        by_m = {r["month"]: r for r in store.rates()}
        # Existing manual override kept untouched!
        self.assertEqual((by_m["2026-12"]["php_per_kwh"], by_m["2026-12"]["source"]), (12.25, "manual"))
        # Missing month added as auto!
        self.assertEqual((by_m["2026-11"]["php_per_kwh"], by_m["2026-11"]["source"]), (12.0508, "auto"))

        # Subsequent sync updates an 'auto' row if SOCOTECO II revises it, still keeps manual intact
        revised = [{"month": "2026-11", "php_per_kwh": 12.06, "note": sr.AUTO_NOTE},
                   {"month": "2026-12", "php_per_kwh": 11.70, "note": sr.AUTO_NOTE}]
        sr.sync_rates(store, fetcher=lambda: revised, now=lambda: datetime(2026, 12, 28, 6, 0))
        by_m2 = {r["month"]: r for r in store.rates()}
        self.assertEqual((by_m2["2026-11"]["php_per_kwh"], by_m2["2026-11"]["source"]), (12.06, "auto"))
        self.assertEqual((by_m2["2026-12"]["php_per_kwh"], by_m2["2026-12"]["source"]), (12.25, "manual"))


if __name__ == "__main__":
    unittest.main()
