"""Backup upload, script run and voucher routes, with a made-up router (no SSH)."""
import os
import sys
from unittest import mock

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import app_harness  # noqa: E402


@pytest.fixture
def web(monkeypatch):
    module, app = app_harness.load()
    ssh = mock.MagicMock()
    ssh.exec_command.return_value = (mock.MagicMock(), mock.MagicMock(), mock.MagicMock())
    ssh.exec_command.return_value[2].read.return_value = b""
    monkeypatch.setattr(module, "paramiko", mock.MagicMock(SSHClient=lambda: ssh))
    os.makedirs(module.BACKUP_DIR, exist_ok=True)
    with open(os.path.join(module.BACKUP_DIR, "r.backup"), "w") as f:
        f.write("x")
    if os.path.exists(module.VOUCHERS_JSON_FILE):
        os.remove(module.VOUCHERS_JSON_FILE)

    def post(route, body):  # the login rules have their own tests
        with app.test_request_context(route, method="POST", json=body):
            module.session["user_role"] = "admin"
            return app.make_response(app.view_functions[app.url_map.bind("").match(route, method="POST")[0]]())
    return module, ssh, post


@pytest.mark.parametrize("target,ip", [("home", "10.0.100.1"), ("redtop", "10.0.0.1")])
def test_upload_goes_to_the_chosen_router(web, target, ip):
    _, ssh, post = web
    answer = post("/upload_backup_to_mt", {"filename": "r.backup", "target": target})
    assert answer.get_json()["status"] == "success"
    assert ssh.connect.call_args[0][0] == ip
    assert "key_filename" in ssh.connect.call_args[1]
    ssh.close.assert_called()


@pytest.mark.parametrize("target", [None, "", "other", ["home"]])
def test_upload_without_a_known_router_sends_nothing(web, target):
    _, ssh, post = web
    assert post("/upload_backup_to_mt", {"filename": "r.backup", "target": target}).status_code == 400
    ssh.connect.assert_not_called()


def test_script_for_an_unknown_router_does_not_run_at_home(web):
    _, ssh, post = web
    assert post("/mikrotik_run_script", {"name": "x", "target": "other"}).status_code == 400
    ssh.connect.assert_not_called()


def test_vouchers_generate_then_consume(web):
    module, ssh, post = web
    assert post("/api/vouchers/generate", {"price": "5", "users": [{"username": "A1"}]}).get_json()["status"] == "success"
    ssh.exec_command.assert_called_once()
    assert module.boarder_vouchers.load() == {"5": ["A1"]}
    assert post("/api/vouchers/consume", {"code": "A1"}).get_json()["status"] == "success"
    assert post("/api/vouchers/consume", {"code": "A1"}).get_json()["status"] == "ignored"


def test_damaged_voucher_file_sends_nothing_and_stays(web):
    module, ssh, post = web
    with open(module.VOUCHERS_JSON_FILE, "w") as f:
        f.write('{"5": ["A1"')
    assert post("/api/vouchers/generate", {"users": [{"username": "B1"}]}).status_code == 500
    ssh.connect.assert_not_called()
    assert post("/api/vouchers/consume", {"code": "A1"}).status_code == 200
    with open(module.VOUCHERS_JSON_FILE) as f:
        assert f.read() == '{"5": ["A1"'
