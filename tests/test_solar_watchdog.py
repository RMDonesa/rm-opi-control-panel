"""The solar watchdog must restart the app only when the polling loop is stuck.

app.py starts threads and hardware clients on import, so the two real functions
are lifted out of its source and run against fakes.
"""

import ast
import os
import unittest
from collections import deque
from types import SimpleNamespace
from unittest import mock

APP = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app.py")
FUNCS = ("solar_watchdog_thread", "solar_polling_thread", "should_alert_solar_insufficient")
CONSTS = ("SOLAR_INSUFFICIENT_START_HOUR",)


def _load_code():
    with open(APP, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    body = [
        n for n in tree.body
        if (isinstance(n, ast.FunctionDef) and n.name in FUNCS)
        or (isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id in CONSTS for t in n.targets))
    ]
    return compile(ast.Module(body=body, type_ignores=[]), APP, "exec")


CODE = _load_code()


class StopLoop(BaseException):
    """Breaks out of the endless loops; BaseException so `except Exception` misses it."""


class Clock:
    def __init__(self, now, max_sleeps):
        self.now, self.left = now, max_sleeps

    def time(self):
        return self.now

    def sleep(self, secs):
        if self.left == 0:
            raise StopLoop
        self.left -= 1
        self.now += secs


def run(func, clock, last_loop, polling=True, station=None):
    exits = []

    def fake_exit(code):
        exits.append(code)
        raise StopLoop

    source = mock.Mock()
    source.get_station_data.side_effect = station or (lambda: None)
    ns = {
        "time": clock, "deque": deque, "solar_source": source, "logger": mock.Mock(),
        "os": SimpleNamespace(environ={}, _exit=fake_exit),
        "flush_solar_pending": mock.Mock(), "print": lambda *a, **k: None,
        "SOLAR_POLLING_ACTIVE": polling, "last_solar_loop_time": last_loop,
    }
    exec(CODE, ns)
    try:
        ns[func]()
    except StopLoop:
        pass
    return ns, exits


class TestPollingHeartbeat(unittest.TestCase):
    def test_outage_still_counts_as_alive(self):
        ns, _ = run("solar_polling_thread", Clock(5000, 0), last_loop=0)
        self.assertEqual(ns["last_solar_loop_time"], 5000)

    def test_polling_error_still_counts_as_alive(self):
        def boom():
            raise RuntimeError("SEMS down")
        ns, _ = run("solar_polling_thread", Clock(5000, 0), last_loop=0, station=boom)
        self.assertEqual(ns["last_solar_loop_time"], 5000)

    def test_paused_loop_stays_alive(self):
        ns, _ = run("solar_polling_thread", Clock(5000, 0), last_loop=0, polling=False)
        self.assertEqual(ns["last_solar_loop_time"], 5000)


class TestWatchdog(unittest.TestCase):
    def test_recent_loop_does_not_restart(self):
        _, exits = run("solar_watchdog_thread", Clock(5000, 5), last_loop=5000)
        self.assertEqual(exits, [])

    def test_stuck_loop_restarts_and_saves_data(self):
        ns, exits = run("solar_watchdog_thread", Clock(5000, 30), last_loop=5000)
        self.assertEqual(exits, [1])
        ns["flush_solar_pending"].assert_called_once()


class TestSolarInsufficientAlert(unittest.TestCase):
    def setUp(self):
        self.ns = {}
        exec(CODE, self.ns)
        self.check = self.ns["should_alert_solar_insufficient"]

    def test_suppressed_before_8am_even_with_pv_and_discharge(self):
        for hour in (5, 6, 7):
            self.assertFalse(self.check(hour, pv_w=250.0, batt_w=-600.0))

    def test_fires_from_8am_when_discharging_over_100w_with_pv(self):
        for hour in (8, 10, 14):
            self.assertTrue(self.check(hour, pv_w=500.0, batt_w=-101.0))

    def test_requires_pv_and_discharge_over_100w(self):
        self.assertFalse(self.check(9, pv_w=0.0, batt_w=-500.0))
        self.assertFalse(self.check(9, pv_w=500.0, batt_w=-100.0))
        self.assertFalse(self.check(9, pv_w=500.0, batt_w=400.0))


if __name__ == "__main__":
    unittest.main()
