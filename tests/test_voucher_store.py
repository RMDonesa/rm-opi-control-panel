import json
import threading

import pytest

from voucher_store import VouchersUnreadable, VoucherStore


def store(tmp_path, text=None):
    path = tmp_path / "mikrotik" / "Vouchers.json"
    if text is not None:
        path.parent.mkdir()
        path.write_text(text)
    return VoucherStore(str(path)), path


def test_first_codes_then_no_doubles(tmp_path):
    s, path = store(tmp_path)
    s.add("5", ["A1", "A2", "A1", ""])
    s.add("5", ["A2", "A3"])
    assert json.loads(path.read_text()) == {"5": ["A1", "A2", "A3"]}


def test_take_returns_the_price_once(tmp_path):
    s, path = store(tmp_path, '{"5": ["A1"], "20": ["B1"]}')
    assert s.take("B1") == "20"
    assert s.take("B1") is None
    assert json.loads(path.read_text()) == {"5": ["A1"], "20": []}


@pytest.mark.parametrize("text", ["", '{"5": ["A1"', "[]", '{"5": "A1"}'])
def test_a_damaged_file_is_never_saved_over(tmp_path, text):
    s, path = store(tmp_path, text)
    with pytest.raises(VouchersUnreadable):
        s.add("5", ["NEW"])
    with pytest.raises(VouchersUnreadable):
        s.take("A1")
    assert path.read_text() == text


def test_changes_at_the_same_time_are_all_kept(tmp_path):
    s, path = store(tmp_path)
    threads = [threading.Thread(target=s.add, args=("5", [f"C{i}"])) for i in range(30)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert len(json.loads(path.read_text())["5"]) == 30
