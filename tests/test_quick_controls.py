"""Quick controls state: what is read, how readings are shared, and that nothing is switched."""
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import quick_controls  # noqa: E402

DEVICES = [{"id": i, "ip": "192.0.2.1", "key": "test", "version": "3.3"} for i in ("a", "b", "other")]


class States(unittest.TestCase):
    def setUp(self):
        f = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False)
        json.dump(DEVICES, f)
        f.close()
        self.addCleanup(os.unlink, f.name)
        self.now, self.asked = 0, []
        self.live = {"a": {"1": True, "2": False}, "b": None}
        self.assigned = [{"id": "a", "dp": 1}, {"id": "a", "dp": 2}, {"id": "b", "dp": 1}]
        self.qc = quick_controls.QuickControls(
            f.name, lambda: {"member_tuya_devices": self.assigned}, self.read, lambda: self.now)

    def read(self, device):
        self.asked.append(device["id"])
        value = self.live[device["id"]]
        if isinstance(value, Exception):
            raise value
        return value

    def on(self, **kw):
        return [s["on"] for s in self.qc.states(**kw)]

    def test_on_off_and_no_answer(self):
        self.assertEqual(self.on(), [True, False, None])
        self.assertEqual(sorted(self.asked), ["a", "b"], "one read per device, assigned ones only")

    def test_error_missing_dp_unknown_device_and_non_switch_are_no_answer(self):
        self.live = {"a": {"2": "high"}, "b": OSError("down")}
        self.assigned.append({"id": "gone", "dp": 1})
        self.assertEqual(self.on(), [None, None, None, None])

    def test_readings_are_shared_then_renewed(self):
        self.on()
        self.now = quick_controls.GOOD_FOR - 1
        self.on()
        self.assertEqual(len(self.asked), 2)
        self.now = quick_controls.GOOD_FOR
        self.on()
        self.assertEqual(self.asked.count("a"), 2)
        self.assertEqual(self.asked.count("b"), 1, "a silent device is asked less often")

    def test_fresh_reads_that_device_now_and_updates_the_shared_reading(self):
        self.on()
        self.live["a"] = {"1": False, "2": False}
        self.assertEqual(self.on(fresh_id="a"), [False, False])
        self.assertEqual(self.on(), [False, False, None])

    def test_fresh_ignores_a_device_that_is_not_assigned(self):
        self.assertEqual(self.qc.states(fresh_id="other"), [])
        self.assertEqual(self.asked, [])

    def test_reply_has_no_key_or_address(self):
        self.assertEqual(set(self.qc.states()[0]), {"id", "dp", "on"})

    def test_reading_never_sends_a_command(self):
        tuya = mock.MagicMock()
        dev = tuya.OutletDevice.return_value
        dev.status.return_value = {"dps": {"1": True}}
        with mock.patch.dict(sys.modules, tinytuya=tuya):
            self.assertEqual(quick_controls.read_device(DEVICES[0]), {"1": True})
            dev.status.return_value = {"Error": "Network Error", "Err": "901"}
            self.assertIsNone(quick_controls.read_device(DEVICES[0]))
        self.assertEqual({c[0] for c in dev.method_calls}, {"set_version", "set_socketTimeout", "status"})


if __name__ == "__main__":
    unittest.main()
