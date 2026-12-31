"""A delete mark stays until the user is gone from the router. Made-up router, no network."""
import importlib
import json
import logging
import os
import sys
from unittest import mock

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MAC = "AA:BB:CC:DD:EE:01"
MARK = {"name": "old", "mac_address": MAC, "profile": "RM_Profile", "comment": "DELETE", "server": "all"}
KEEP = {"name": "keep", "mac_address": "", "profile": "RM_Profile", "comment": "phone", "server": "all"}
LIVE_OLD = {"name": "old", "mac-address": MAC, "profile": "RM_Profile_heavy", "comment": "phone"}
LIVE_KEEP = {"name": "keep", "profile": "RM_Profile", "comment": "phone"}


@pytest.fixture
def sync(tmp_path, monkeypatch):
    for name in ("paramiko", "librouteros"):
        monkeypatch.setitem(sys.modules, name, mock.MagicMock())
    monkeypatch.delitem(sys.modules, "hotspot_sync", raising=False)
    with mock.patch("os.makedirs"), mock.patch("logging.FileHandler", lambda *_: logging.NullHandler()):
        module = importlib.import_module("hotspot_sync")
    for name in ("LOCAL_FILE", "CONSOLIDATED_FILE", "DIRTY_FLAG_FILE"):
        monkeypatch.setattr(module, name, str(tmp_path / name))
    (tmp_path / "CONSOLIDATED_FILE").write_text(json.dumps([MARK, KEEP]))
    (tmp_path / "DIRTY_FLAG_FILE").write_text("dirty")
    yield module
    sys.modules.pop("hotspot_sync", None)


def run(sync, monkeypatch, reads, ssh_ok=True):
    """reads: what the router lists each time it is asked. None: it does not answer."""
    reads, sent = iter(reads), []

    def api():
        users = next(reads)
        if users is None:
            raise OSError("no answer")
        return lambda _cmd: users

    monkeypatch.setattr(sync, "get_api", api)
    monkeypatch.setattr(sync, "run_ssh_commands", lambda c: sent.extend(c) or ssh_ok)
    sync.stage_provision()
    with open(sync.CONSOLIDATED_FILE) as f:
        return sent, [u["name"] for u in json.load(f)]


def test_mark_goes_once_the_user_is_gone(sync, monkeypatch):
    sent, left = run(sync, monkeypatch, [[LIVE_OLD, LIVE_KEEP], [LIVE_KEEP], [LIVE_KEEP]])
    assert sent == ['/ip hotspot user remove [find name="old"]']
    assert left == ["keep"]
    assert not os.path.exists(sync.DIRTY_FLAG_FILE)


@pytest.mark.parametrize("after", [[LIVE_OLD, LIVE_KEEP], None])
def test_mark_stays_when_the_removal_is_not_proven(sync, monkeypatch, after):
    _, left = run(sync, monkeypatch, [[LIVE_OLD, LIVE_KEEP], after, [LIVE_OLD, LIVE_KEEP]], ssh_ok=False)
    assert left == ["keep", "old"]
    assert os.path.exists(sync.DIRTY_FLAG_FILE)


def test_a_kept_mark_is_tried_again_and_never_adds_the_user(sync, monkeypatch):
    full = [LIVE_OLD, LIVE_KEEP]
    run(sync, monkeypatch, [full, full, full], ssh_ok=False)
    sent, left = run(sync, monkeypatch, [full, [LIVE_KEEP], [LIVE_KEEP]])
    assert sent == ['/ip hotspot user remove [find name="old"]']
    assert left == ["keep"]


def test_mark_of_a_user_already_gone_is_dropped(sync, monkeypatch):
    sent, left = run(sync, monkeypatch, [[LIVE_KEEP], [LIVE_KEEP]])
    assert sent == [] and left == ["keep"]
