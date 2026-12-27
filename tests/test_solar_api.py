"""Solar health routes: access, input checks and gaps in the trend."""
import os
import sys
import tempfile
import unittest
from datetime import date, timedelta
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    from flask import Flask
except ImportError:
    raise unittest.SkipTest("flask not installed")
import solar_health  # noqa: E402
from solar_store import SolarStore  # noqa: E402


class TestApi(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.store = SolarStore(os.path.join(self.dir.name, "m.db"))
        source = mock.Mock(status=lambda: {"source": None, "age_s": None})
        self.patch = mock.patch.dict(solar_health._state, store=self.store, source=source)
        self.patch.start()
        app = Flask(__name__)
        app.secret_key = "test"
        app.register_blueprint(solar_health.bp)
        self.client = app.test_client()

    def tearDown(self):
        self.patch.stop()
        self.dir.cleanup()

    def sign_in(self, role):
        with self.client.session_transaction() as s:
            s["user_role"] = role

    def test_needs_sign_in(self):
        for url in ("/api/solar/health", "/api/solar/trend", "/api/solar/cleanings", "/api/solar/ledger", "/api/solar/rates", "/api/solar/roi"):
            self.assertEqual(self.client.get(url).status_code, 401)

    def test_empty_database_still_answers(self):
        self.sign_in("member")
        self.assertEqual(self.client.get("/api/solar/health").json["badge"], "Insufficient Clear Data")
        self.assertEqual(self.client.get("/api/solar/trend").json["days"], [])

    def test_only_admin_logs_cleanings(self):
        self.sign_in("member")
        self.assertEqual(self.client.post("/api/solar/cleanings", json={"date": "2026-12-01"}).status_code, 403)
        self.sign_in("admin")
        tomorrow = (date.today() + timedelta(days=1)).isoformat()
        for bad in ("", "nope", tomorrow):
            self.assertEqual(self.client.post("/api/solar/cleanings", json={"date": bad}).status_code, 400)
        new = self.client.post("/api/solar/cleanings", json={"date": "2026-12-01", "notes": "x" * 999}).json
        self.assertEqual(len(self.client.get("/api/solar/cleanings").json[0]["notes"]), 300)
        self.assertEqual(self.client.delete(f"/api/solar/cleanings/{new['id']}").status_code, 200)

    def test_missing_and_partial_days_are_gaps(self):
        self.sign_in("member")
        for back, samples in ((5, 0), (4, 288), (2, 10), (1, 288)):
            self.store.save_daily({"date": (date.today() - timedelta(days=back)).isoformat(), "kwh": 30, "samples": samples})
        days = self.client.get("/api/solar/trend").json["days"]
        self.assertEqual([d["kwh"] for d in days], [30, 30, None, None, 30])
        self.assertEqual(self.client.get("/api/solar/trend?range=5d").status_code, 400)

    def test_ledger_and_rates_access_and_validation(self):
        self.sign_in("member")
        led = self.client.get("/api/solar/ledger")
        self.assertEqual(led.status_code, 200)
        self.assertFalse(led.json["can_edit"])
        self.assertEqual(self.client.get("/api/solar/rates").status_code, 200)
        self.assertEqual(self.client.post("/api/solar/rates", json={"month": "2026-12", "php_per_kwh": 11.5}).status_code, 403)
        self.assertEqual(self.client.delete("/api/solar/rates/2026-12").status_code, 403)

        self.sign_in("admin")
        self.assertTrue(self.client.get("/api/solar/ledger").json["can_edit"])
        for payload in ({"month": "bad", "php_per_kwh": 11}, {"month": "2026-12", "php_per_kwh": 0},
                        {"month": "2026-12", "php_per_kwh": 999}):
            self.assertEqual(self.client.post("/api/solar/rates", json=payload).status_code, 400)
        ok = self.client.post("/api/solar/rates", json={"month": "2026-12", "php_per_kwh": 11.456, "note": "n" * 200})
        self.assertEqual(ok.status_code, 200)
        self.assertEqual(len(ok.json["rate"]["note"]), 120)
        self.assertEqual(self.client.get("/api/solar/rates").json["rates"][0]["php_per_kwh"], 11.456)
        self.assertEqual(self.client.delete("/api/solar/rates/2026-12").status_code, 200)
        self.assertEqual(self.client.delete("/api/solar/rates/2026-12").status_code, 404)
        self.assertEqual(self.client.delete("/api/solar/rates/not-a-month").status_code, 400)

        with mock.patch("socoteco_rates.sync_rates", return_value={"fetched": 12, "saved": 12, "skipped_manual": 0, "latest": {"month": "2026-12", "php_per_kwh": 11.6799}, "synced_at": "2026-12-27T13:15"}):
            self.sign_in("member")
            self.assertEqual(self.client.post("/api/solar/rates/sync").status_code, 403)
            self.sign_in("admin")
            syn = self.client.post("/api/solar/rates/sync")
            self.assertEqual((syn.status_code, syn.json["saved"]), (200, 12))

        with mock.patch("sems_history.sync_cloud_history", return_value={"since": "2026-04-17", "alarms_fetched": 72, "alarms_added": 10, "alarms_updated": 0, "cloud_days": 250, "daily_filled": 19, "synced_at": "2026-12-27T14:00"}):
            self.sign_in("member")
            self.assertEqual(self.client.post("/api/solar/cloud/sync").status_code, 403)
            self.sign_in("admin")
            cs = self.client.post("/api/solar/cloud/sync")
            self.assertEqual((cs.status_code, cs.json["alarms_added"]), (200, 10))

    def test_roi_access_and_validation(self):
        self.sign_in("member")
        self.assertEqual(self.client.get("/api/solar/roi").status_code, 403)
        self.assertEqual(self.client.post("/api/solar/roi", json={
            "initial_capex_php": 395000, "extra_capex_php": 124000, "baseline_kwh_month": 600, "summer_boost_pct": 15,
        }).status_code, 403)
        m_roi = self.client.get("/api/solar/ledger").json["roi"]
        self.assertTrue(m_roi["amounts_hidden"])
        self.assertNotIn("total_capex_php", m_roi["config"])
        self.assertNotIn("saved_php", m_roi["actual_usage"])

        self.sign_in("admin")
        got = self.client.get("/api/solar/roi")
        self.assertEqual(got.status_code, 200)
        self.assertEqual(got.json["config"]["total_capex_php"], 519000.0)
        self.assertEqual(got.json["config"]["baseline_kwh_month"], 634.0)
        self.assertEqual(got.json["config"]["summer_boost_pct"], 15.0)
        for bad in ({"initial_capex_php": 0, "baseline_kwh_month": 634},
                    {"initial_capex_php": 395000, "extra_capex_php": -10, "baseline_kwh_month": 634},
                    {"initial_capex_php": 395000, "extra_capex_php": 0, "baseline_kwh_month": 0},
                    {"initial_capex_php": 395000, "extra_capex_php": 0, "baseline_kwh_month": 634, "summer_boost_pct": 120}):
            self.assertEqual(self.client.post("/api/solar/roi", json=bad).status_code, 400)

        saved = self.client.post("/api/solar/roi", json={
            "initial_capex_php": 395000, "extra_capex_php": 0, "baseline_kwh_month": 600, "summer_boost_pct": 10,
        })
        self.assertEqual(saved.status_code, 200)
        self.assertEqual(saved.json["config"]["total_capex_php"], 395000.0)
        a_roi = self.client.get("/api/solar/ledger").json["roi"]
        self.assertFalse(a_roi.get("amounts_hidden", False))
        self.assertEqual(a_roi["config"]["total_capex_php"], 395000.0)
        self.assertEqual(a_roi["config"]["baseline_kwh_month"], 600.0)


if __name__ == "__main__":
    unittest.main()
