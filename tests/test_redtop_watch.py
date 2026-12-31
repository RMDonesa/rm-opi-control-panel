"""Redtop online check: states, one alert per outage, and the numbers. No network."""
import json
import os
import sys
import threading

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import app_harness  # noqa: E402
import redtop_watch as rw  # noqa: E402

app_harness.load()


class Place:
    def __init__(self, path):
        self.path, self.now, self.state, self.sent, self.reads = str(path), 1_000_000.0, rw.ONLINE, [], []
        self.answer = {"uptime": "3d2h", "users": 31}
        self.start()

    def start(self):  # also a restart of the dashboard
        self.watch = rw.Watch(self.path, lambda *m: self.sent.append(m), self.read, lambda: self.state, lambda: self.now)

    def read(self):
        self.reads.append(self.now)
        if isinstance(self.answer, Exception):
            raise self.answer
        return self.answer

    def minutes(self, state, count):
        self.state = state
        for _ in range(count):
            self.now += 60
            self.watch.check()


@pytest.fixture
def place(tmp_path, monkeypatch):
    class Now(threading.Thread):  # runs at once
        def start(self):
            self.run()
    monkeypatch.setattr(rw.threading, "Thread", Now)
    return Place(tmp_path / "outage.json")


@pytest.mark.parametrize("panel,router,internet,state", [
    (True, True, True, rw.ONLINE), (False, True, True, rw.PANEL_DOWN), (True, False, True, rw.ROUTER_DOWN),
    (False, False, True, rw.UNREACHABLE), (False, False, False, rw.UNKNOWN)])
def test_every_state(monkeypatch, panel, router, internet, state):
    monkeypatch.setattr(rw, "_panel_up", lambda: panel)
    monkeypatch.setattr(rw, "_connects", lambda a: router if a == rw.ROUTER else internet)
    assert rw.look() == state


def test_one_lost_packet_is_no_trouble(monkeypatch):
    answers = iter([False, True])
    monkeypatch.setattr(rw, "_panel_up", lambda: next(answers))
    monkeypatch.setattr(rw, "_connects", lambda a: True)
    assert rw.look() == rw.ONLINE


@pytest.mark.parametrize("state", list(rw.TROUBLE))
def test_one_alert_after_five_checks_and_one_when_back(place, state):
    place.minutes(state, 4)
    assert place.sent == []
    place.minutes(state, 20)
    assert place.sent == [("Redtop is offline", rw.TROUBLE[state], False)]
    place.minutes(rw.ONLINE, 3)
    assert len(place.sent) == 2
    assert place.sent[1] == ("Redtop is back", "Redtop is online again. It was away for 24 min.", True)
    place.minutes(state, 5)
    assert len(place.sent) == 3


def test_a_short_blip_says_nothing(place):
    for _ in range(5):
        place.minutes(rw.UNREACHABLE, 4)
        place.minutes(rw.ONLINE, 1)
    assert place.sent == [] and not os.path.exists(place.path)


def test_home_without_internet_says_nothing(place):
    place.minutes(rw.UNKNOWN, 30)
    assert place.sent == []
    assert place.watch.view()["down_ago"] is None
    place.minutes(rw.UNREACHABLE, 5)
    place.minutes(rw.UNKNOWN, 5)  # must not count as "back"
    assert len(place.sent) == 1


def test_a_restart_repeats_nothing_and_still_tells_when_back(place):
    place.minutes(rw.UNREACHABLE, 6)
    place.start()
    place.minutes(rw.UNREACHABLE, 10)
    assert len(place.sent) == 1
    assert place.watch.view()["down_ago"] == 15 * 60
    place.minutes(rw.ONLINE, 1)
    assert place.sent[1][1].endswith("16 min.")
    place.start()
    place.minutes(rw.ONLINE, 1)
    assert len(place.sent) == 2


@pytest.mark.parametrize("text", ["", "[]", '{"since": null}', "{"])
def test_a_damaged_file_does_not_stop_the_check(tmp_path, text):
    (tmp_path / "outage.json").write_text(text)
    place = Place(tmp_path / "outage.json")
    place.minutes(rw.UNREACHABLE, 5)
    assert len(place.sent) == 1
    assert json.loads((tmp_path / "outage.json").read_text())["since"] > 0


def test_numbers_are_read_once_a_minute_and_kept_when_redtop_is_away(place):
    place.minutes(rw.ONLINE, 1)
    place.watch.view()
    assert place.watch.view()["numbers"] == {"uptime": "3d2h", "users": 31, "ago": 0}
    assert len(place.reads) == 1
    place.minutes(rw.UNREACHABLE, 30)
    seen = place.watch.view()
    assert seen["numbers"]["ago"] == 1800 and seen["state"] == rw.UNREACHABLE and len(place.reads) == 1


def test_a_failed_read_keeps_the_old_numbers_and_tries_again(place):
    place.minutes(rw.ONLINE, 1)
    place.watch.view()
    place.answer = OSError("no")
    place.minutes(rw.ONLINE, 2)
    place.watch.view()
    assert place.watch.view()["numbers"]["ago"] == 120
    place.answer = {"uptime": "1m", "users": None}
    place.minutes(rw.ONLINE, 2)
    place.watch.view()
    assert place.watch.view()["numbers"] == {"uptime": "1m", "users": None, "ago": 0}


def test_duration():
    assert [rw.duration(s) for s in (-5, 20, 3599, 3660, 90000)] == ["1 min", "1 min", "1 h 0 min", "1 h 1 min", "1 d 1 h"]


@pytest.mark.parametrize("role,code", [("admin", 200), ("member", 403), (None, 401)])
def test_only_admins_see_it(role, code):
    module, app = app_harness.load()
    client = app.test_client()
    if role:
        _sign_in(client, role)
    assert client.get("/api/redtop").status_code == code


def _sign_in(client, role):
    with client.session_transaction() as s:
        s["user_role"], s["user_email"], s["email"] = role, "a@example.com", "a@example.com"


def test_the_alert_starts_as_a_phone_alert_for_the_admin():
    module, _ = app_harness.load()
    assert module.route.settings()["redtop_offline"] == {"tts": False, "pushover": False, "telegram": False, "ntfy": True, "admin": True}
    assert module.route.settings()["isp_failover"]["admin"] is False
