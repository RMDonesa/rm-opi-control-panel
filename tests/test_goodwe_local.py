"""Local GoodWe reader: register parsing and frame checks, against a real ESC capture."""
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import goodwe_local as gl  # noqa: E402

with open(os.path.join(ROOT, "tests/fixtures/goodwe_esc.json"), encoding="utf-8") as f:
    CAP = json.load(f)
RUNNING, BATTERY = bytes.fromhex(CAP["running"]), bytes.fromhex(CAP["battery"])


class TestFrames(unittest.TestCase):
    def test_request_is_read_only(self):
        self.assertEqual(gl.build_request(35100, 125)[:6].hex(), "f703891c007d")

    def test_valid_frame(self):
        self.assertEqual(len(gl.payload(RUNNING, 125)), 250)

    def test_corrupt_frame_rejected(self):
        bad = bytearray(RUNNING)
        bad[40] ^= 0xFF
        with self.assertRaises(gl.GoodweError):
            gl.payload(bytes(bad), 125)

    def test_short_or_wrong_length_rejected(self):
        for frame in (b"", RUNNING[:50], BATTERY):
            with self.assertRaises(gl.GoodweError):
                gl.payload(frame, 125)


class TestParse(unittest.TestCase):
    def setUp(self):
        self.r = gl.parse(gl.payload(RUNNING, 125), gl.payload(BATTERY, 24))

    def test_mppt2_uses_the_pv3_volts_and_pv2_power(self):
        r = self.r
        self.assertEqual((r["m1_v"], r["m1_a"], r["m1_w"]), (247.7, 5.5, 1368))
        self.assertEqual((r["m2_v"], r["m2_a"], r["m2_w"]), (254.4, 4.3, 1126))
        self.assertEqual(r["pv_w"], 2494)

    def test_energy_and_grid(self):
        r = self.r
        self.assertEqual((r["e_day"], r["e_load_day"]), (21.5, 23.1))
        self.assertEqual((r["vac"], r["freq"]), (236.1, 50.27))
        self.assertEqual(r["grid_w"], -41)          # 41 W exported; import is positive
        self.assertEqual(r["load_w"], 2309 - 41)

    def test_battery_charging_is_positive(self):
        self.assertEqual((r := self.r)["soc"], 99)
        self.assertEqual(r["bms_temp"], 34.0)
        self.assertEqual(gl.battery_watts(1341, 2), -1341)   # discharging (seen live)
        self.assertEqual(gl.battery_watts(-3500, 3), 3500)
        self.assertEqual(gl.battery_watts(3500, 3), 3500)

    def test_status(self):
        self.assertEqual(self.r["status"], "Normal")
        self.assertEqual(gl.status_text(1, 1 << 18), "Isolation Failure")
        self.assertEqual(gl.status_text(3, 0), "Fault")
        self.assertEqual(gl.status_text(2, 0), "Off-grid")


if __name__ == "__main__":
    unittest.main()
