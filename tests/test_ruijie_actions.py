"""Reconnect and restart: a device is always released, and refused requests send nothing."""
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ruijie_actions as ra  # noqa: E402
import ruijie_seen as rs  # noqa: E402
from ruijie_wifi import RuijieError  # noqa: E402

PHONE, WIRED, PI = "aa:aa:aa:aa:aa:01", "aa:aa:aa:aa:aa:02", "aa:aa:aa:aa:aa:03"


def user(mac, wired=False, signal=-70):
    return {"mac": mac, "name": "Phone", "ip": "192.0.2.9", "wired": wired, "signal": None if wired else signal}


class FakeRouter:
    def __init__(self):
        self.blocked, self.sent, self.kind, self.fail = [], [], "deny", {}
        self.on = True

    def overview(self):
        return {"access_points": [
            {"sn": "S1", "name": "Main", "online": self.on, "users": [user(PHONE), user(WIRED, True), user(PI)]}],
            "other_users": []}

    def call(self, method, module, data=None, timeout=None):
        if method != "acConfig.get":
            self.sent.append((method, module, data))
        effect = self.fail.get(method)
        if effect == "refuse":
            return {"rcode": "03510001"}
        if effect == "offline":
            raise RuijieError("offline", "no answer")
        if method == "acConfig.get":
            return {"type": self.kind, "macList": [{"mac": m} for m in self.blocked], "axMacList": []}
        if method == "acConfig.add":
            self.blocked.append(data["mac"].upper())  # the router may write it differently
            if effect == "lost":
                raise RuijieError("offline", "no answer")
        if method == "acConfig.del":
            self.blocked = [m for m in self.blocked if m not in data["macList"]]
        return {"rcode": "00000000"}


class Base(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = os.path.join(folder.name, "sub", "release.json")
        self.now = 1000.0
        self.router = FakeRouter()
        self.actions = self.start()

    def start(self):
        return ra.Actions(self.router, self.path, own=lambda: {PI}, clock=lambda: self.now)

    def refused(self, code, fn, *args):
        with self.assertRaises(RuijieError) as e:
            fn(*args)
        self.assertEqual(e.exception.code, code)


class Reconnect(Base):
    def test_blocks_then_releases(self):
        self.actions.reconnect(PHONE.upper())
        self.assertEqual(self.router.sent, [("acConfig.add", "wirelessMacFilter",
                                             {"mac": PHONE, "name": "Phone", "type": "deny"})])
        self.actions.release_due()
        self.assertEqual(len(self.router.blocked), 1)  # not yet
        self.now += ra.BLOCK_SECONDS
        self.actions.release_due()
        self.assertEqual((self.router.blocked, self.actions.pending), ([], {}))
        with open(self.path) as f:
            self.assertEqual(json.load(f), {})

    def test_released_after_a_dashboard_restart(self):
        self.actions.reconnect(PHONE)
        self.actions = self.start()
        self.now += ra.BLOCK_SECONDS
        self.actions.release_due()
        self.assertEqual(self.router.blocked, [])

    def test_release_is_saved_before_the_block_is_sent(self):
        real, seen = self.router.call, []

        def call(method, *a, **k):
            if method == "acConfig.add":
                with open(self.path) as f:
                    seen.append(PHONE in json.load(f))
            return real(method, *a, **k)
        with mock.patch.object(self.router, "call", call):
            self.actions.reconnect(PHONE)
        self.assertEqual(seen, [True])

    def test_nothing_is_sent_when_the_release_cannot_be_saved(self):
        with mock.patch.object(self.actions, "_save", side_effect=OSError):
            self.refused("disk", self.actions.reconnect, PHONE)
        self.assertEqual((self.router.sent, self.actions.pending), ([], {}))

    def test_failed_release_is_kept_and_tried_again(self):
        self.actions.reconnect(PHONE)
        self.now += ra.BLOCK_SECONDS
        for effect in ("offline", "refuse"):
            self.router.fail = {"acConfig.del": effect}
            with self.assertRaises(RuijieError):
                self.actions.release_due()
            self.assertIn(PHONE, self.actions.pending)
        self.now += ra.LATE_SECONDS + 1
        self.assertTrue(self.actions.status()["reconnecting"][0]["late"])
        self.router.fail = {}
        self.actions.release_due()
        self.assertEqual((self.router.blocked, self.actions.status()["reconnecting"]), ([], []))

    def test_lost_answer_is_still_released(self):
        self.router.fail = {"acConfig.add": "lost"}
        self.refused("offline", self.actions.reconnect, PHONE)
        self.now += ra.BLOCK_SECONDS
        self.actions.release_due()
        self.assertEqual(self.router.blocked, [])
        self.assertIn(PHONE, self.actions.pending)  # it may still arrive late
        self.router.blocked = [PHONE]
        self.now += ra.WATCH_SECONDS
        self.actions.release_due()
        self.assertEqual((self.router.blocked, self.actions.pending), ([], {}))

    def test_refused_without_sending(self):
        self.refused("wired", self.actions.reconnect, WIRED)
        self.refused("own", self.actions.reconnect, PI)
        self.refused("gone", self.actions.reconnect, "aa:aa:aa:aa:aa:99")
        self.refused("gone", self.actions.reconnect, None)
        self.router.blocked = [PHONE]  # blocked by the owner on purpose: must stay so
        self.refused("refused", self.actions.reconnect, PHONE)
        self.router.blocked, self.router.kind = [], "allow"
        self.refused("refused", self.actions.reconnect, PHONE)
        self.assertEqual((self.router.sent, self.actions.pending), ([], {}))

    def test_other_blocked_devices_are_left_alone(self):
        self.router.blocked = ["bb:bb"]
        self.actions.reconnect(PHONE)
        self.now += ra.BLOCK_SECONDS
        self.actions.release_due()
        self.assertEqual(self.router.blocked, ["bb:bb"])


class Restart(Base):
    def test_sends_only_that_serial_and_not_twice(self):
        self.assertEqual(self.actions.restart("S1"), {"name": "Main"})
        self.assertEqual(self.router.sent, [("devSta.set", "devReboot", {"sn": ["S1"]})])
        self.refused("busy", self.actions.restart, "S1")
        self.assertEqual(self.actions.status()["restarting"], ["S1"])
        self.now += ra.RESTART_GAP
        self.actions.restart("S1")

    def test_refused_without_sending(self):
        self.refused("gone", self.actions.restart, "S9")
        self.refused("gone", self.actions.restart, None)
        self.router.on = False
        self.refused("gone", self.actions.restart, "S1")
        self.router.on = True
        self.actions.reconnect(PHONE)
        self.refused("busy", self.actions.restart, "S1")
        self.assertEqual([s[0] for s in self.router.sent], ["acConfig.add"])

    def test_a_refusal_can_be_tried_again(self):
        self.router.fail = {"devSta.set": "refuse"}
        self.refused("refused", self.actions.restart, "S1")
        self.router.fail = {}
        self.actions.restart("S1")


class Seen(Base):
    def view(self, sn, signal):
        aps = [{"sn": s, "name": n, "users": []} for s, n in (("S1", "Main"), ("S2", "Outside"))]
        next(a for a in aps if a["sn"] == sn)["users"].append(user(PHONE, signal=signal))
        return {"access_points": aps, "other_users": []}

    def test_shows_the_last_signal_on_the_other_one(self):
        path = os.path.join(os.path.dirname(self.path), "seen.json")
        seen = rs.Seen(path, clock=lambda: self.now)
        self.assertNotIn("elsewhere", seen.update(self.view("S1", -78))["access_points"][0]["users"][0])
        self.now += rs.SAVE_SECONDS
        d = seen.update(self.view("S2", -55))
        self.assertEqual(d["access_points"][1]["users"][0]["elsewhere"],
                         {"name": "Main", "signal": -78, "age": rs.SAVE_SECONDS, "readings": 1})
        again = rs.Seen(path, clock=lambda: self.now).update(self.view("S1", -80))
        self.assertEqual(again["access_points"][0]["users"][0]["elsewhere"]["signal"], -55)
        self.now += rs.KEEP_SECONDS
        self.assertNotIn("elsewhere", seen.update(self.view("S1", -80))["access_points"][0]["users"][0])

    def test_average_of_a_stay(self):
        path = os.path.join(os.path.dirname(self.path), "seen.json")
        seen = rs.Seen(path, clock=lambda: self.now)

        def read(signal, wait=300):
            self.now += wait
            return seen.update(self.view("S1", signal))["access_points"][0]["users"][0]["average"]
        self.assertEqual([read(-80), read(-80), read(-80), read(-80)], [-80] * 4)
        self.assertEqual(read(-50), -74)  # one lucky reading out of five
        for _ in range(20):
            last = read(-60)
        self.assertEqual(last, -60)       # it follows a lasting change
        self.assertEqual(read(-85, wait=rs.NEW_STAY + 1), -85)  # back after a while: a new stay
        self.assertEqual(seen.data[PHONE]["S1"][2], 1)

    def test_reads_the_older_file(self):
        path = os.path.join(os.path.dirname(self.path), "seen.json")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            json.dump({PHONE: {"S2": [-55, self.now]}}, f)
        d = rs.Seen(path, clock=lambda: self.now).update(self.view("S1", -80))
        self.assertEqual(d["access_points"][0]["users"][0]["elsewhere"],
                         {"name": "Outside", "signal": -55, "age": 0, "readings": 1})


try:
    import flask  # noqa: F401
    import app_harness
except ImportError:
    app_harness = None


@unittest.skipIf(app_harness is None, "flask is not installed")
class Route(unittest.TestCase):
    def setUp(self):
        self.opi, self.app = app_harness.load()

    def post(self, body):
        with self.app.test_request_context("/ruijie/action", method="POST", json=body):
            out = self.app.make_response(self.opi.ruijie_action())
            return out.status_code, out.get_json()

    def test_actions(self):
        c = self.opi.ruijie_control
        with mock.patch.object(c, "reconnect", return_value={"name": "P", "seconds": 15}) as r, \
                mock.patch.object(c, "restart", side_effect=RuijieError("busy", "wait")) as s:
            self.assertEqual(self.post({"action": "reconnect", "mac": PHONE})[1]["status"], "success")
            self.assertEqual(self.post({"action": "restart", "sn": "S1"})[1]["message"], "wait")
            self.assertEqual(self.post({"action": "reset"})[0], 400)
        self.assertEqual((r.call_args.args, s.call_args.args), ((PHONE,), ("S1",)))

    def test_admin_only(self):
        import access_control
        self.assertEqual(access_control.POLICY["/ruijie/action"], access_control.ADMIN)


if __name__ == "__main__":
    unittest.main()
