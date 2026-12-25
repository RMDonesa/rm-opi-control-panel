"""NAS soft shutdown and Abort: the real command strings run in a local shell with stand-ins.

Nothing reaches the NAS: no ssh is used, and poweroff, Docker, the fan files and the UGREEN
tool are replaced by stubs in a temp folder. The 40-minute wait is shortened to 2 seconds.
"""
import ast
import os
import subprocess
import tempfile
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UGREEN = "/usr/local/emhttp/plugins/ugreen-nas-control/backend/ugreen-nas-ctl"


def nas_commands():
    """cmd_map of nas_control(), read from the source so app.py is never imported."""
    with open(os.path.join(ROOT, "app.py"), encoding="utf-8") as f:
        tree = ast.parse(f.read())
    for fn in ast.walk(tree):
        if isinstance(fn, ast.FunctionDef) and fn.name == "nas_control":
            for node in ast.walk(fn):
                if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "cmd_map":
                    return ast.literal_eval(node.value)
    raise AssertionError("cmd_map not found in nas_control()")


class NasSoftShutdown(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="nas-test-")
        self.log = os.path.join(self.dir, "log")
        open(self.log, "w").close()
        for name in ("poweroff", "killall", "ugreen", "docker"):
            self.stub(name, f'echo "{name} $*" >> "{self.log}"')
        # The old Abort used killall: keep that behaviour, but only for this test's own wait.
        self.stub("killall", 'pkill -f "^sleep 2[.]0417$" ; true')
        self.fan = os.path.join(self.dir, "hwmon", "hwmon4")
        os.makedirs(self.fan)
        for f in ("pwm3", "pwm3_enable"):
            with open(os.path.join(self.fan, f), "w") as h:
                h.write("0")

    def stub(self, name, body):
        path = os.path.join(self.dir, name)
        with open(path, "w") as h:
            h.write(f"#!/bin/sh\n{body}\n")
        os.chmod(path, 0o755)

    def run_local(self, action):
        cmd = nas_commands()[action]
        for old, new in ((UGREEN, f"{self.dir}/ugreen"), ("/etc/rc.d/rc.docker", f"{self.dir}/docker"),
                         ("/sys/class/hwmon", f"{self.dir}/hwmon"), ("/etc/rc.d/", f"{self.dir}/none/"),
                         ("/usr/local/", f"{self.dir}/none/"),
                         ("sleep 2400", "sleep 2.0417"), ("sleep 10 ", "sleep 0.5 ")):
            cmd = cmd.replace(old, new)
        env = dict(os.environ, PATH=f"{self.dir}:{os.environ['PATH']}")
        subprocess.run(["bash", "-c", cmd], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10)

    def calls(self):
        with open(self.log) as h:
            return h.read().split("\n")

    def fan_value(self):
        with open(os.path.join(self.fan, "pwm3")) as h:
            return h.read().strip()

    def test_fan_goes_full_after_ugreen_stops_then_powers_off(self):
        self.run_local("soft_shutdown")
        time.sleep(1.2)
        self.assertIn("ugreen stop", self.calls())
        self.assertEqual(self.fan_value(), "255")
        self.assertNotIn("poweroff ", self.calls())
        time.sleep(2.5)
        self.assertIn("poweroff ", self.calls())

    def test_abort_during_cooldown_never_powers_off(self):
        self.run_local("soft_shutdown")
        time.sleep(1.2)
        self.run_local("cancel_shutdown")
        time.sleep(2.5)
        self.assertNotIn("poweroff ", self.calls())
        self.assertIn("ugreen start", self.calls())
        self.assertIn("docker start", self.calls())

    def test_abort_right_away_never_powers_off(self):
        self.run_local("soft_shutdown")
        time.sleep(0.2)
        self.run_local("cancel_shutdown")
        time.sleep(3.5)
        self.assertNotIn("poweroff ", self.calls())
        self.assertNotIn("ugreen stop", self.calls())


if __name__ == "__main__":
    unittest.main()
