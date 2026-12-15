"""Reminder engine with a fake clock and a fake ntfy (med_reminder/engine.py, now.py)."""
import os
import re
import sys
import tempfile
import unittest
from datetime import date, datetime, timedelta
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    import flask  # noqa: F401
except ImportError:
    raise unittest.SkipTest("flask not installed")
from med_reminder import db, engine, meds  # noqa: E402
from med_reminder.app import create_app  # noqa: E402
from med_reminder.schedule import preset_schedules  # noqa: E402

DAY = date(2026, 12, 16)


class FakeNtfy:
    public_url = "https://med.example"

    def __init__(self):
        self.sent, self.deleted, self.fail = [], [], False

    def publish(self, msg):
        if self.fail:
            return False
        self.sent.append(msg)
        return True

    def delete(self, topic, seq):
        self.deleted.append((topic, seq))
        return True


def at(hh, mm=0):
    return datetime(DAY.year, DAY.month, DAY.day, hh, mm)


class EngineTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "med.db")
        db.init(self.path)
        self.ntfy = FakeNtfy()
        with db.connect(self.path) as c:
            c.execute("UPDATE patient SET ntfy_topic='med-test'")

    def tearDown(self):
        self.tmp.cleanup()

    def add(self, preset="QD", meal_rule="none", offset=30, nickname="Sugar pill", stock=None):
        med = {k: None for k in meds.MED_COLUMNS}
        med.update(generic_name="Metformin", strength="500 mg", nickname=nickname, dose_qty=1,
                   dose_unit="tablet", frequency=preset, meal_rule=meal_rule,
                   meal_offset_min=offset, start_date="2026-12-01", is_prn=0, stock_qty=stock)
        with db.connect(self.path) as c:
            return meds.save(c, 1, med, preset_schedules(preset))

    def tick(self, now):
        with db.connect(self.path) as c:
            engine.tick(c, self.ntfy, now, "https://med.example/now?k=x")

    def group(self):
        with db.connect(self.path) as c:
            return c.execute("SELECT * FROM dose_group ORDER BY id").fetchall()

    def press(self, msg, label, now):
        url = next(a["url"] for a in msg["actions"] if a["label"].startswith(label))
        tok = url.rsplit("/", 1)[1]
        with db.connect(self.path) as c:
            from med_reminder import notify
            gid, action = notify.use_token(c, tok, now)
            return engine.act(c, self.ntfy, gid, action, now)

    def test_after_meal_full_flow(self):
        self.add(meal_rule="after", offset=30, stock=10)
        self.tick(at(0, 5))
        self.assertEqual(self.ntfy.sent, [])
        self.tick(at(7, 0))
        ask = self.ntfy.sent[-1]
        self.assertIn("have you eaten", ask["title"])
        self.assertEqual(ask["sequence_id"], self.group()[0]["seq_id"])
        self.assertEqual([a["label"] for a in ask["actions"]], ["I ate ✓", "Snooze 15m", "Open"])
        self.assertIn("remind you at 07:35", self.press(ask, "I ate", at(7, 5)))
        self.assertEqual(self.ntfy.deleted, [("med-test", "med-g1")])
        self.tick(at(7, 20))
        self.assertEqual(len(self.ntfy.sent), 1)          # still waiting the 30 min
        self.tick(at(7, 35))
        take = self.ntfy.sent[-1]
        self.assertIn("Take now", take["title"])
        self.assertIn("Sugar pill (Metformin 500 mg) × 1 tablet", take["message"])
        self.press(take, "Took all", at(7, 36))
        self.assertEqual(self.group()[0]["phase"], "done")
        with db.connect(self.path) as c:
            self.assertEqual(c.execute("SELECT stock_qty FROM medication").fetchone()[0], 9)
            self.assertEqual(c.execute("SELECT state FROM dose").fetchone()[0], "taken")

    def test_second_tap_does_nothing(self):
        self.add()
        self.tick(at(7))
        take = self.ntfy.sent[-1]
        self.press(take, "Took all", at(7, 1))
        url = take["actions"][1]["url"]   # snooze button on another phone
        with db.connect(self.path) as c:
            from med_reminder import notify
            gid, action = notify.use_token(c, url.rsplit("/", 1)[1], at(7, 2))
            self.assertEqual(engine.act(c, self.ntfy, gid, action, at(7, 2)), "Already done.")
            self.assertIsNone(notify.use_token(c, take["actions"][0]["url"].rsplit("/", 1)[1], at(7, 3)))

    def test_repeat_then_snooze(self):
        self.add()
        self.tick(at(7))
        self.tick(at(7, 15))
        again = self.ntfy.sent[-1]
        self.assertTrue(again["title"].startswith("(2)"))
        self.assertEqual(again["priority"], 4)
        self.press(again, "Snooze", at(7, 16))
        self.tick(at(7, 25))
        self.assertEqual(len(self.ntfy.sent), 2)
        self.tick(at(7, 26))
        self.assertEqual(len(self.ntfy.sent), 3)

    def test_repeats_stop_at_cap(self):
        self.add()
        for i in range(engine.MAX_REPEATS + 3):
            self.tick(at(7) + timedelta(minutes=15 * i))
        self.assertEqual(len(self.ntfy.sent), engine.MAX_REPEATS + 1)

    def test_before_meal_sends_eat_now(self):
        self.add(meal_rule="before", offset=30)
        self.tick(at(6, 30))
        take = self.ntfy.sent[-1]
        self.assertIn("Take before eating", take["message"])
        self.press(take, "Took all", at(6, 31))
        self.tick(at(7, 1))
        self.assertIn("You can eat now (Breakfast)", self.ntfy.sent[-1]["title"])
        self.assertEqual(self.group()[0]["phase"], "done")

    def test_failed_send_retries(self):
        self.add()
        self.ntfy.fail = True
        self.tick(at(7))
        self.assertEqual(self.group()[0]["phase"], "scheduled")
        self.ntfy.fail = False
        self.tick(at(7, 1))
        self.assertEqual(self.group()[0]["phase"], "waiting_take")

    def test_grouping_one_message(self):
        self.add(nickname="A")
        self.add(nickname="B")
        self.tick(at(7))
        self.assertEqual(len(self.ntfy.sent), 1)
        self.assertIn("(2)", self.ntfy.sent[0]["title"])

    def test_edit_replans_unstarted_only(self):
        mid = self.add(preset="BID")
        self.tick(at(7))
        with db.connect(self.path) as c:
            c.execute("DELETE FROM schedule WHERE medication_id=?", (mid,))
            c.execute("INSERT INTO schedule (medication_id, kind, anchor_key, days_mask) "
                      "VALUES (?, 'anchor', 'breakfast', 127)", (mid,))
            p = c.execute("SELECT * FROM patient").fetchone()
            engine.plan_day(c, p, DAY, at(8))
        phases = [g["phase"] for g in self.group()]
        self.assertEqual(phases, ["waiting_take"])        # dinner group gone, breakfast kept


class NowPageTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "med.db")
        self.ntfy = FakeNtfy()
        self.app = create_app(self.path, password="pw", notifier=self.ntfy)
        self.client = self.app.test_client()

    def tearDown(self):
        self.tmp.cleanup()

    def test_now_needs_key_and_act_needs_token(self):
        self.assertEqual(self.client.get("/now").status_code, 403)
        with db.connect(self.path) as c:
            key = c.execute("SELECT now_key FROM patient").fetchone()[0]
        r = self.client.get(f"/now?k={key}")
        self.assertEqual(r.status_code, 200)
        self.assertIn("Nothing due right now", r.get_data(as_text=True))
        r = self.client.post("/api/act/not-a-token")
        self.assertIn("expired", r.get_data(as_text=True))
        self.assertEqual(self.client.get("/admin").status_code, 302)   # patient is not admin

    def test_taken_from_now_page_clears_phones(self):
        with db.connect(self.path) as c:
            c.execute("UPDATE patient SET ntfy_topic='med-test'")
            key = c.execute("SELECT now_key FROM patient").fetchone()[0]
        EngineTests.add(self, preset="QD")
        today = datetime.now().replace(hour=7, minute=0, second=0, microsecond=0)
        with db.connect(self.path) as c:
            engine.tick(c, self.ntfy, today - timedelta(hours=7) + timedelta(minutes=5), "")
            engine.tick(c, self.ntfy, today, "")
        fixed = today + timedelta(minutes=1)
        with mock.patch("med_reminder.now._now", return_value=fixed):
            html = self.client.get(f"/now?k={key}").get_data(as_text=True)
            self.assertIn("Take now", html)
            csrf = re.search(r'name="csrf" value="([^"]+)"', html).group(1)
            url = re.search(r'action="(/now/dose/\d+/taken)"', html).group(1)
            self.client.post(url, data={"csrf": csrf})
        self.assertEqual(self.ntfy.deleted, [("med-test", "med-g1")])


if __name__ == "__main__":
    unittest.main()
