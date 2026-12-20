"""The Elegoo worker must register again when the printer stops answering it.

The printer keeps broadcasting changes to everyone, so data still arrives after
it forgets our registration. app.py starts threads on import, so the real worker
is lifted out of its source and run against a fake printer.
"""

import ast
import json
import os
import unittest
from types import SimpleNamespace
from unittest import mock

APP = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app.py")


def _load_code():
    with open(APP, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    body = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "_elegoo_mqtt_worker"]
    return compile(ast.Module(body=body, type_ignores=[]), APP, "exec")


CODE = _load_code()


class StopLoop(BaseException):
    """Breaks out of the endless loop; BaseException so `except Exception` misses it."""


class FakePrinter:
    """MQTT client and clock in one. Broadcasts on every sleep, answers only if registered."""

    def __init__(self, forget_at=None, seconds=90):
        self.now, self.end, self.forget_at = 5000.0, 5000.0 + seconds, forget_at
        self.registered, self.registrations, self.connects, self.replies = False, [], 0, []

    # clock
    def time(self):
        return self.now

    def sleep(self, secs):
        self.now += secs
        if self.now >= self.end:
            raise StopLoop
        if self.forget_at is not None and self.now >= 5000 + self.forget_at:
            self.registered, self.forget_at = False, None
        if self.connects:
            self._send("elegoo/SN/api_status", {"extruder": {"temperature": 140}})

    # client
    def connect(self, *a, **k):
        self.connects += 1

    def publish(self, topic, payload, qos=0):
        if topic.endswith("api_register"):
            self.registered = True
            self.registrations.append(self.now)
        elif self.registered and json.loads(payload).get("method") == 1002:
            self.replies.append(self.now)
            self._send(topic.replace("api_request", "api_response"), {"print_status": {"state": "printing"}})

    def _send(self, topic, result):
        self.on_message(self, None, SimpleNamespace(
            topic=topic, payload=json.dumps({"result": result}).encode()))

    def is_connected(self):
        return True

    def username_pw_set(self, *a): pass
    def loop_start(self): pass
    def loop_stop(self): pass
    def disconnect(self): pass


def run(printer):
    state = {"printers": {"elegoo_cc2": {"online": False, "state": "offline", "last_seen": 0}}}
    ns = {
        "time": printer, "json": json, "os": os, "logger": mock.Mock(), "printer_monitor_state": state,
        "paho_mqtt": SimpleNamespace(Client=lambda **k: printer,
                                     CallbackAPIVersion=SimpleNamespace(VERSION2=2)),
        "_fmt_duration_hms": str, "_fmt_est_finish": str,
    }
    exec(CODE, ns)
    try:
        ns["_elegoo_mqtt_worker"]()
    except StopLoop:
        pass
    return state["printers"]["elegoo_cc2"]


class TestElegooRegistration(unittest.TestCase):
    def test_registers_again_when_printer_forgets_us(self):
        p = FakePrinter(forget_at=20)
        el = run(p)
        self.assertGreater(p.replies[-1], p.end - 10, "status requests stay unanswered")
        self.assertEqual(p.connects, 1, "a working connection should be kept")
        self.assertEqual(el["state"], "printing")

    def test_no_extra_registration_while_answered(self):
        p = FakePrinter()
        run(p)
        self.assertEqual(len(p.registrations), 1)

    def test_full_status_requested_about_every_ten_seconds(self):
        p = FakePrinter(seconds=100)
        run(p)
        self.assertLessEqual(len(p.replies), 11, "pushes carry changes; no need to poll every 4 s")
        self.assertGreaterEqual(len(p.replies), 9)


if __name__ == "__main__":
    unittest.main()
