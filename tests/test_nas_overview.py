"""NAS overview: parsing of the NAS output, and what is reported when parts are missing."""
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import nas_overview  # noqa: E402

OUT = """CPU|cpu  100 0 100 800 0 0 0 0 0 0
CPU|cpu  120 0 105 870 5 0 0 0 0 0
UP|1423470.78
MEM|MemTotal:|16000000
MEM|MemAvailable:|4000000
CPUTEMP|69000
FAN|0
FAN|3325
POOL|cache_drive|1000|340|ONLINE
POOL|main_data|2000|1160|DEGRADED
DISK|parity|*
DISK|cache_drive|37
DISK|cache_drive2|39
DISK|main_data|*
CT|zeta|running|Up 5 hours (healthy)
CT|Alpha|running|Up 2 days (unhealthy)
CT|obico|exited|Exited (0) 11 hours ago
CT|Unraid-Cloudflared-Tunnel|running|Up 2 weeks
DOCKER_OK
"""


class Parse(unittest.TestCase):
    def test_resources(self):
        r = nas_overview.parse(OUT)["resources"]
        self.assertEqual((r["cpu"], r["cpu_temp"], r["fan_rpm"]), (25, 69, 3325))
        self.assertEqual(r["memory"]["percent"], 75)
        ssd, hdd = r["storage"]
        self.assertEqual((ssd["percent"], ssd["temp"]), (34, 39))
        self.assertEqual((hdd["percent"], hdd["temp"], hdd["health"]), (58, None, "DEGRADED"))

    def test_containers(self):
        c = nas_overview.parse(OUT)["containers"]
        self.assertEqual([x["name"] for x in c], ["Alpha", "Unraid-Cloudflared-Tunnel", "zeta", "obico"])
        self.assertEqual([x["state"] for x in c], ["warn", "on", "on", "off"])
        self.assertEqual(c[2]["detail"], "Up 5 hours")

    def test_missing_values_are_none_not_zero(self):
        d = nas_overview.parse("")
        self.assertIsNone(d["containers"], "Docker stopped is not the same as no containers")
        self.assertEqual(d["resources"]["storage"], [])
        for k in ("cpu", "cpu_temp", "memory", "fan_rpm", "uptime"):
            self.assertIsNone(d["resources"][k], k)


class Overview(unittest.TestCase):
    def run_with(self, out, port=True):
        with mock.patch.object(nas_overview, "_ssh", return_value=out), \
             mock.patch.object(nas_overview, "_port_open", return_value=port):
            d = nas_overview.overview()
        return d, {s["id"]: s["state"] for s in d["services"]}

    def test_all_up(self):
        d, s = self.run_with(OUT)
        self.assertTrue(d["reachable"])
        self.assertEqual(set(s.values()), {"on"})

    def test_ssh_down_leaves_tunnel_unknown(self):
        d, s = self.run_with(None)
        self.assertFalse(d["reachable"])
        self.assertIsNone(d["resources"])
        self.assertEqual((s["tunnel"], s["unraid"]), ("unknown", "on"))

    def test_tunnel_off(self):
        _, s = self.run_with(OUT.replace("Tunnel|running|Up 2 weeks", "Tunnel|exited|Exited (1)"), port=False)
        self.assertEqual(set(s.values()), {"off"})


if __name__ == "__main__":
    unittest.main()
