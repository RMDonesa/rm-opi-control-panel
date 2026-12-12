"""Inverter alarms: one alert per fault, honest history, delivery after an internet outage."""
import os
import sys
import tempfile
import unittest
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from solar_advisor import build_health  # noqa: E402
from solar_alarms import KINDS, VOICE, AlarmTracker, active_alarms, send_all  # noqa: E402
from solar_store import SolarStore  # noqa: E402

OK = {"errors": 0, "mode": 1, "bms_errors": 0, "bms_warnings": 0}
INSULATION, GRID = {**OK, "errors": 1 << 18}, {**OK, "errors": 1 << 9}


class TestTracker(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.store = SolarStore(os.path.join(self.dir.name, "m.db"))
        self.now, self.sent = datetime(2026, 12, 13, 9, 0), []
        self.tracker = self.new_tracker()

    def tearDown(self):
        self.dir.cleanup()

    def new_tracker(self):
        return AlarmTracker(self.store, lambda *a: self.sent.append(a), now=lambda: self.now)

    def feed(self, reading, minutes=1):
        for _ in range(minutes):
            self.tracker.process(reading)
            self.now += timedelta(minutes=1)

    def test_one_alert_for_a_lasting_fault_then_one_when_it_clears(self):
        self.feed(OK, 3)
        self.feed(INSULATION, 30)
        self.assertEqual([s[0] for s in self.sent], ["Solar alarm: Insulation failure"])
        self.assertTrue(self.sent[0][3])
        self.feed(OK, 7)
        self.assertEqual(len(self.sent), 2)
        self.assertEqual(self.sent[1][1], "Ended 9:33 AM after about 30 min.")
        self.assertEqual((self.store.alarms()[0]["started"], self.store.alarms()[0]["ended"]),
                         ("2026-12-13 09:03", "2026-12-13 09:33"))

    def test_flicker_stays_one_alarm(self):
        for _ in range(5):
            self.feed(GRID, 1)
            self.feed(OK, 2)
        self.assertEqual((len(self.sent), len(self.store.alarms())), (1, 1))

    def test_restart_does_not_alert_again_but_still_clears(self):
        self.feed(GRID, 2)
        self.tracker = self.new_tracker()
        self.feed(GRID, 2)
        self.assertEqual(len(self.sent), 1)
        self.feed(OK, 7)
        self.assertEqual(len(self.sent), 2)

    def test_cloud_reading_neither_starts_nor_clears(self):
        self.feed(INSULATION)
        self.feed({"errors": None}, 20)
        self.assertEqual((len(self.sent), self.store.alarms()[0]["ended"]), (1, None))

    def test_battery_warning_is_listed_without_alert_and_error_alerts(self):
        self.feed({**OK, "bms_warnings": 1 << 8})
        self.assertEqual((self.store.alarms()[0]["title"], self.sent), ("Battery: Cell imbalance", []))
        self.feed({**OK, "bms_errors": 1 << 9})
        self.assertEqual(self.sent[0][0], "Solar alarm: Battery: Battery lock")

    def test_off_grid_mode_is_one_grid_alarm(self):
        self.assertEqual(active_alarms({**GRID, "mode": 2}), {"inv:9": "Grid power lost"})
        self.assertEqual(active_alarms({**OK, "mode": 3}), {"inv:fault": "Inverter stopped with a fault"})

    def test_brownout_with_many_codes_is_one_alert_and_one_recovery(self):
        burst = {**OK, "errors": 1 << 9 | 1 << 14 | 1 << 17 | 1 << 29, "mode": 2, "soc": 85}
        self.feed(burst, 3)
        self.feed({**GRID, "mode": 2}, 10)      # the other codes clear first
        self.assertEqual([s[0] for s in self.sent], ["Brownout: grid power is out"])
        self.assertEqual(self.sent[0][2], VOICE["outage"] + " Battery at 85 percent.")
        self.assertEqual(len(self.store.alarms()), 4)
        self.feed(OK, 7)
        self.assertEqual(self.sent[1:], [("Grid power is back to normal", "Ended 9:13 AM after about 13 min.",
                                          VOICE["restored"], False)])

    def test_bad_voltage_alerts_again_only_when_power_is_lost(self):
        low = {**OK, "errors": 1 << 17}
        self.feed(low, 2)
        self.feed({**OK, "errors": 1 << 17 | 1 << 29}, 2)
        self.assertEqual([s[2] for s in self.sent], [VOICE["unstable"]])
        self.feed({**GRID, "mode": 2}, 2)
        self.assertEqual([s[2] for s in self.sent], [VOICE["unstable"], VOICE["outage"]])

    def test_restart_keeps_the_brownout_start_time(self):
        self.feed(GRID, 10)
        self.tracker = self.new_tracker()
        self.feed(OK, 7)
        self.assertEqual(self.sent[-1][1], "Ended 9:10 AM after about 10 min.")

    def test_own_fault_during_a_brownout_still_alerts_as_urgent(self):
        self.feed(GRID)
        self.feed({**OK, "errors": 1 << 9 | 1 << 12 | 1 << 13})
        self.assertEqual((len(self.sent), self.sent[1][2], self.sent[1][3]), (2, VOICE["cooling"], True))

    def test_spoken_wording_can_be_cached(self):
        self.assertLessEqual(set(KINDS.values()), set(VOICE))
        self.assertFalse([v for v in VOICE.values() if any(ch.isdigit() for ch in v)])

    def test_bad_reading_never_breaks_polling(self):
        self.tracker.process({"errors": 1, "bms_errors": 0})


class TestDelivery(unittest.TestCase):
    def test_retries_only_the_failed_channel(self):
        calls, answers = [], iter([(False, "Telegram request failed"), RuntimeError("down"), (True, "Sent")])

        def telegram():
            answer = next(answers)
            if isinstance(answer, Exception):
                raise answer
            return answer
        senders = {"Pushover": lambda: (calls.append("p"), (True, "Sent"))[1], "Telegram": telegram}
        self.assertEqual(send_all(senders, sleep=lambda s: None), [])
        self.assertEqual(calls, ["p"])

    def test_missing_credentials_are_not_retried(self):
        waits = []
        send_all({"Telegram": lambda: (False, "Set TELEGRAM_BOT_TOKEN in .env")}, sleep=waits.append)
        self.assertEqual(waits, [])


class TestAdvice(unittest.TestCase):
    def test_brownout_is_not_a_hardware_fault(self):
        row = {"date": "2026-12-12", "clear_index": None, "m1_share": None, "s1_share": None, "errors": 1 << 9,
               "inv_temp_max": 50, "bms_temp_max": 35, "soh": 100, "grid_bad_min": 0, "rain_mm": 0, "vac_min": 230}
        h = build_health([row], [], "2026-12-12")
        self.assertNotEqual(h["badge"], "Check String / Hardware")
        self.assertEqual({c["key"]: c["status"] for c in h["categories"]}["grid"], "watch")


if __name__ == "__main__":
    unittest.main()
