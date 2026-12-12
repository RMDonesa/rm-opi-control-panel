"""Unit tests for Obico auto on/off."""

import os
import tempfile
import unittest

import obico_power as op


class Rig:
    """A fake NAS, printers and clock around a real ObicoPower."""

    def __init__(self, path, container="running", online=False):
        self.now, self.container, self.online = 1000.0, container, online
        self.monitoring, self.ready, self.start_works = True, True, True
        self.cmds, self.alerts = [], []
        self.op = op.ObicoPower(
            printers_online=lambda: self.online, monitoring_enabled=lambda: self.monitoring,
            notify=lambda t, m: self.alerts.append(t), settings_file=path,
            ssh=self.ssh, http_ready=lambda: self.container == "running" and self.ready,
            clock=lambda: self.now)

    def ssh(self, cmd, timeout=15):
        if self.container is None:
            return None
        if "inspect" in cmd:
            return 0, self.container
        self.cmds.append(cmd.split()[1])
        if "start" in cmd and self.start_works:
            self.container = "running"
        if "stop" in cmd:
            self.container = "exited"
        return 0, ""

    def run(self, secs, step=10):
        end = self.now + secs
        while self.now < end:
            self.op.tick()
            self.now += step


class TestObicoPower(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.path = os.path.join(self.dir.name, "obico.json")

    def rig(self, **kw):
        return Rig(self.path, **kw)

    def test_stops_only_after_ten_minutes_offline(self):
        r = self.rig()
        r.run(590)
        self.assertEqual(r.cmds, [])
        r.run(30)
        self.assertEqual(r.cmds, ["stop"])
        self.assertEqual(r.op.status()["state"], "stopped")

    def test_blip_resets_countdown(self):
        r = self.rig()
        r.run(500)
        r.online = True
        r.run(20)
        r.online = False
        r.run(500)
        self.assertEqual(r.cmds, [])

    def test_printer_online_starts_obico(self):
        r = self.rig(container="exited")
        r.run(60)
        self.assertEqual(r.cmds, [])
        r.online = True
        r.run(60)
        self.assertEqual(r.cmds, ["start"])
        self.assertEqual(r.op.status()["state"], "running")

    def test_power_button_starts_then_expires_if_printer_never_appears(self):
        r = self.rig(container="exited")
        r.run(700)
        r.op.printer_power_on()
        r.run(30)
        self.assertEqual(r.cmds, ["start"])
        r.run(620)
        self.assertEqual(r.cmds, ["start", "stop"])

    def test_paused_monitoring_leaves_obico_alone_and_restarts_countdown(self):
        r = self.rig()
        r.monitoring = False
        r.run(2000)
        r.monitoring = True
        r.run(590)
        self.assertEqual(r.cmds, [])

    def test_paused_monitoring_still_honours_power_button(self):
        r = self.rig(container="exited")
        r.monitoring = False
        r.op.printer_power_on()
        r.run(30)
        self.assertEqual(r.cmds, ["start"])

    def test_always_on_starts_and_never_stops(self):
        r = self.rig(container="exited")
        r.op.set_mode("on")
        r.run(3000)
        self.assertEqual(r.cmds, ["start"])
        self.assertEqual(self.rig().op.status()["mode"], "on")  # survives a restart

    def test_back_to_auto_gives_full_countdown(self):
        r = self.rig()
        r.op.set_mode("on")
        r.run(3000)
        r.op.set_mode("auto")
        r.run(590)
        self.assertEqual(r.cmds, [])

    def test_bad_mode_rejected(self):
        with self.assertRaises(ValueError):
            self.rig().op.set_mode("off")

    def test_failed_start_retries_and_alerts_once(self):
        r = self.rig(container="exited", online=True)
        r.start_works = False
        r.run(1200)
        self.assertGreater(r.cmds.count("start"), 3)
        self.assertEqual(len(r.alerts), 1)

    def test_running_but_not_answering_alerts_without_restarting(self):
        r = self.rig(online=True)
        r.ready = False
        r.run(1200)
        self.assertEqual((r.cmds, len(r.alerts)), ([], 1))
        self.assertEqual(r.op.status()["state"], "starting")

    def test_nas_unreachable_alerts_only_when_a_printer_is_online(self):
        r = self.rig(container=None)
        r.run(1200)
        self.assertEqual((r.op.status()["state"], r.alerts), ("unreachable", []))
        r.online = True
        r.run(1200)
        self.assertEqual(len(r.alerts), 1)

    def test_status_reports_stop_countdown(self):
        r = self.rig()
        r.run(60)
        self.assertEqual(r.op.status()["stops_at"], 1600.0)
        r.online = True
        r.run(20)
        self.assertIsNone(r.op.status()["stops_at"])


if __name__ == "__main__":
    unittest.main()
