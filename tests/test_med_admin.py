"""Admin pages of the medication reminder: login, add → review → save, edit, stop, meal times."""
import os
import re
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    import flask  # noqa: F401
except ImportError:
    raise unittest.SkipTest("flask not installed")
from med_reminder import db  # noqa: E402
from med_reminder.app import create_app  # noqa: E402

FORM = {"generic_name": "Metformin", "nickname": "Sugar pill", "strength": "500 mg",
        "dose_qty": "1", "dose_unit": "tablet", "frequency": "BID", "meal_rule": "after",
        "start_date": "2026-12-01", "instructions_verbatim": "After breakfast and dinner"}


class AdminTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "med.db")
        self.client = create_app(self.path, password="pw").test_client()

    def tearDown(self):
        self.tmp.cleanup()

    def csrf(self, url="/login"):
        html = self.client.get(url).get_data(as_text=True)
        return re.search(r'name="csrf" value="([^"]+)"', html).group(1)

    def login(self):
        r = self.client.post("/login", data={"password": "pw", "csrf": self.csrf()})
        self.assertEqual(r.status_code, 302)
        return self.csrf("/admin")

    def rows(self, sql):
        with db.connect(self.path) as c:
            return c.execute(sql).fetchall()

    def test_requires_login_and_csrf(self):
        self.assertEqual(self.client.get("/admin").status_code, 302)
        self.assertEqual(self.client.post("/login", data={"password": "pw"}).status_code, 400)
        r = self.client.post("/login", data={"password": "nope", "csrf": self.csrf()})
        self.assertIn("Wrong password", r.get_data(as_text=True))
        self.assertEqual(self.client.get("/healthz").status_code, 200)

    def test_add_goes_through_review_before_saving(self):
        token = self.login()
        r = self.client.post("/admin/meds/review", data={**FORM, "csrf": token})
        html = r.get_data(as_text=True)
        self.assertIn("Check before saving", html)
        self.assertIn("Breakfast", html)
        self.assertEqual(self.rows("SELECT * FROM medication"), [])
        r = self.client.post("/admin/meds/confirm", data={**FORM, "csrf": token})
        self.assertEqual(r.status_code, 302)
        med = self.rows("SELECT * FROM medication")[0]
        self.assertEqual((med["nickname"], med["meal_offset_min"]), ("Sugar pill", 30))
        keys = [s["anchor_key"] for s in self.rows("SELECT * FROM schedule")]
        self.assertEqual(keys, ["breakfast", "dinner"])
        page = self.client.get("/admin").get_data(as_text=True)
        self.assertIn("asks “Have you eaten?” first", page)
        self.assertIn("med_added", [e["kind"] for e in self.rows("SELECT * FROM event")])

    def test_errors_keep_values(self):
        token = self.login()
        bad = {**FORM, "generic_name": "", "dose_qty": "x", "csrf": token}
        r = self.client.post("/admin/meds/review", data=bad)
        html = r.get_data(as_text=True)
        self.assertEqual(r.status_code, 422)
        self.assertIn("Enter a number.", html)
        self.assertIn('value="Sugar pill"', html)

    def test_edit_replaces_schedule_and_stop(self):
        token = self.login()
        self.client.post("/admin/meds/confirm", data={**FORM, "csrf": token})
        mid = self.rows("SELECT id FROM medication")[0]["id"]
        self.assertIn('value="Sugar pill"', self.client.get(f"/admin/meds/{mid}/edit").get_data(as_text=True))
        self.client.post("/admin/meds/confirm", data={**FORM, "frequency": "Q8H",
                                                      "first_time": "07:00", "med_id": mid,
                                                      "csrf": token})
        sch = self.rows("SELECT * FROM schedule")
        self.assertEqual([(s["kind"], s["first_time"]) for s in sch], [("interval", "07:00")])
        self.client.post(f"/admin/meds/{mid}/stop", data={"csrf": token})
        self.assertEqual(self.rows("SELECT active FROM medication")[0]["active"], 0)

    def test_meal_times(self):
        token = self.login()
        self.client.post("/admin/settings", data={"name": "Tatay", "anchor_breakfast": "06:30",
                                                  "csrf": token})
        a = self.rows("SELECT time FROM anchor WHERE key='breakfast'")[0]["time"]
        self.assertEqual(a, "06:30")
        self.assertEqual(self.rows("SELECT name FROM patient")[0]["name"], "Tatay")


if __name__ == "__main__":
    unittest.main()
