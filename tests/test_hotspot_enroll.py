"""IoT enrollment against a fake router whose API is lazy, like the real librouteros."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import hotspot_enroll as he  # noqa: E402

MAC = "14:95:69:00:00:01"
OTHER = "14:95:69:00:00:02"
LEASE_FIELDS = {"address", "address-lists", "rate-limit", "queue-type", "comment", "mac-address", "server"}


class FakeRouter:
    def __init__(self, leases=(), bindings=(), arp=(), ignore_set=False):
        self.t = {"/ip/dhcp-server/lease": [dict(x) for x in leases],
                  "/ip/hotspot/ip-binding": [dict(x) for x in bindings], "/ip/arp": [dict(x) for x in arp]}
        self.ignore_set, self.writes, self.n = ignore_set, [], 0

    def __call__(self, cmd, **kw):  # generator: nothing runs until it is read
        path, verb = cmd.rsplit("/", 1)
        rows = self.t[path]
        if verb == "print":
            yield from [dict(r) for r in rows]
            return
        self.writes.append((cmd, kw))
        if path.endswith("lease") and set(kw) - LEASE_FIELDS - {".id"}:
            raise ValueError(f"unknown parameter {set(kw) - LEASE_FIELDS}")
        if verb == "add":
            self.n += 1
            rows.append({".id": f"*N{self.n}", "dynamic": False, **kw})
        row = next((r for r in rows if r.get(".id") == kw.get(".id")), None)
        if verb == "make-static":
            row["dynamic"] = False
        if verb == "set" and not self.ignore_set:
            row.update(kw)
        yield from ()


def lease(mac=MAC, ip="10.0.100.162", dynamic=True, _id="*1"):
    return {".id": _id, "mac-address": mac, "address": ip, "active-address": ip, "dynamic": dynamic}


class Enroll(unittest.TestCase):
    def test_dynamic_lease_becomes_static_in_range(self):
        r = FakeRouter([lease(), lease(OTHER, "10.0.100.50", False, "*2")])
        out = he.enroll_device(r, MAC.lower(), "Garden")
        self.assertEqual((out["ip"], out["restart_needed"]), ("10.0.100.51", True))
        row = r.t["/ip/dhcp-server/lease"][0]
        self.assertEqual((row["address"], row["dynamic"], row["address-lists"], row["comment"]),
                         ("10.0.100.51", False, "IOT-Device", "IOT - Garden"))
        self.assertEqual(r.t["/ip/hotspot/ip-binding"][0]["type"], "bypassed")
        self.assertFalse(any("remove" in c for c, _ in r.writes))

    def test_no_lease_adds_one(self):
        r = FakeRouter()
        self.assertEqual(he.enroll_device(r, MAC, "")["ip"], "10.0.100.50")

    def test_keeps_static_ip_already_in_range(self):
        r = FakeRouter([lease(ip="10.0.100.93", dynamic=False)])
        out = he.enroll_device(r, MAC, "IOT cam")
        self.assertEqual((out["ip"], out["restart_needed"]), ("10.0.100.93", False))

    def test_skips_ip_in_use_without_a_lease(self):
        r = FakeRouter([lease()], arp=[{"address": "10.0.100.50", "mac-address": OTHER, "complete": True}])
        self.assertEqual(he.enroll_device(r, MAC, "x")["ip"], "10.0.100.51")

    def test_existing_binding_is_updated(self):
        r = FakeRouter([lease()], bindings=[{".id": "*9", "mac-address": MAC, "type": "blocked", "address": "10.0.100.162"}])
        he.enroll_device(r, MAC, "x")
        self.assertEqual(len(r.t["/ip/hotspot/ip-binding"]), 1)
        self.assertEqual((r.t["/ip/hotspot/ip-binding"][0]["type"], r.t["/ip/hotspot/ip-binding"][0]["address"]),
                         ("bypassed", "10.0.100.50"))

    def test_error_when_router_does_not_keep_it(self):
        with self.assertRaises(he.EnrollError):
            he.enroll_device(FakeRouter([lease()], ignore_set=True), MAC, "x")

    def test_full_range(self):
        with self.assertRaises(he.EnrollError):
            he.pick_ip({f"10.0.100.{n}" for n in range(50, 150)})


if __name__ == "__main__":
    unittest.main()
