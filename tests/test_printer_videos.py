"""Printer timelapse copying: naming, listing, NAS fetch, delete only after a good copy."""

import json
import os
import tempfile
import unittest
import urllib.parse

import printer_video_sources as src
import printer_videos as pv

SM_FILES = [
    {"path": "G-Clamp deeper_PETG_2h14m_20261218033337.mp4", "size": 15480374, "modified": 3},
    {"path": "G-Clamp deeper_PETG_2h14m_20261218033337.jpg", "size": 3576, "modified": 3},
    {"path": "G-Clamp deeper_PETG_2h14m_20261218033337_cover.jpg", "size": 42326, "modified": 3},
    {"path": "Neat Esboo_PETG_1h29m_20260921125201.mp4", "size": 1102808, "modified": 1},
    {"path": "20261106-174048.zip", "size": 386867876, "modified": 2},
]
EL_HISTORY = [
    {"task_id": "a1", "task_name": "ECC2_part_2m38s.gcode", "begin_time": 1797508800,
     "time_lapse_video_status": 2, "time_lapse_video_size": 296117,
     "time_lapse_video_url": "video/ECC2_part_2m38s.gcode20261206090828.mp4"},
    {"task_id": "a2", "task_name": "frames.gcode", "begin_time": 1797500000,
     "time_lapse_video_status": 1, "time_lapse_video_size": 0,
     "time_lapse_video_url": "picture/frames.gcode20261121062426"},
]


class TestNames(unittest.TestCase):
    def test_snapmaker_name(self):
        self.assertEqual(src.snapmaker_name("G-Clamp deeper_PETG_2h14m_20261218033337.mp4"),
                         "20261218-033337_G-Clamp-deeper_PETG_2h14m")

    def test_odd_names_are_safe(self):
        for raw in ("../../etc/passwd", ".hidden", "a b/c?d&e", "", "x" * 400):
            self.assertRegex(src.safe_part(raw), pv.NAME_RE)

    def test_elegoo_name(self):
        self.assertEqual(src.elegoo_name(EL_HISTORY[0], tz_offset_sec=8 * 3600),
                         "20261217-200000_ECC2_part_2m38s")


class TestSources(unittest.TestCase):
    def test_snapmaker_items(self):
        items = src.snapmaker_items("h", 7125, get_json=lambda url: {"result": SM_FILES})
        self.assertEqual([i["name"] for i in items],
                         ["20260921-125201_Neat-Esboo_PETG_1h29m", "20261218-033337_G-Clamp-deeper_PETG_2h14m"])
        clamp = items[1]
        self.assertTrue(clamp["thumb_url"].endswith("_cover.jpg"))
        self.assertEqual(len(clamp["delete_urls"]), 3)  # video + both thumbnails, never the zip
        self.assertNotIn(" ", clamp["url"])
        self.assertFalse(any(".zip" in u for i in items for u in i["delete_urls"]))

    def test_elegoo_only_ready_videos(self):
        items = src.elegoo_items(EL_HISTORY, "h", "123456")
        self.assertEqual(len(items), 1)
        q = urllib.parse.parse_qs(urllib.parse.urlsplit(items[0]["url"]).query)
        self.assertEqual(q["file_name"], [EL_HISTORY[0]["time_lapse_video_url"]])
        self.assertEqual(items[0]["delete_urls"], [])


def item(i, delete=True):
    return {"id": f"id{i}", "name": f"2026-v{i}", "url": f"http://h/{i}", "size": 10 + i,
            "thumb_url": "", "delete_urls": [f"http://h/del{i}"] if delete else []}


class Harness:
    def __init__(self, items, fetch_ok=True, state="standby", online=True):
        self.items, self.fetch_ok, self.calls, self.deleted = items, fetch_ok, [], []
        self.printer = {"online": online, "state": state, "ip": "h", "port": 7125}
        self.dir = tempfile.mkdtemp()
        self.state_file = os.path.join(self.dir, "pv.json")

    def make(self):
        return pv.PrinterVideos(
            get_printer=lambda k: self.printer if k == "snapmaker_u1" else {"online": False},
            state_file=self.state_file, env={"NAS_SSH_KEY": ""}, runner=self.runner,
            lister=lambda k, p: self.items, deleter=self.deleted.append, clock=lambda: 1000)

    def runner(self, argv, stdin_text, timeout):
        self.calls.append((argv[-1], stdin_text))
        return (0, "ok 11", "") if self.fetch_ok else (4, "error size 1 != 11", "")


class TestSync(unittest.TestCase):
    def test_copies_then_deletes_and_remembers(self):
        h = Harness([item(1), item(2)])
        v = h.make()
        self.assertEqual(v.sync_printer("snapmaker_u1"), "2 on printer, 2 new")
        self.assertIn("fetch snapmaker_u1 2026-v1 11", h.calls[0][0])
        self.assertEqual(h.calls[0][1], "http://h/1\n\n")  # URL on stdin, not the command line
        self.assertEqual(h.deleted, ["http://h/del1", "http://h/del2"])
        saved = json.load(open(h.state_file))["saved"]["snapmaker_u1"]
        self.assertEqual(sorted(saved), ["id1", "id2"])
        h.calls.clear()
        h.make().sync_printer("snapmaker_u1")  # new instance reads the state file
        self.assertEqual(h.calls, [], "already saved videos are not fetched again")

    def test_names_with_brackets_are_quoted_for_the_nas_shell(self):
        it = dict(item(1), name="20261217-123626_Ingenious-Snicket-(2)_PETG_10m7s")
        h = Harness([it])
        h.make().sync_printer("snapmaker_u1")
        self.assertIn("fetch snapmaker_u1 '20261217-123626_Ingenious-Snicket-(2)_PETG_10m7s' 11", h.calls[0][0])

    def test_failed_copy_is_never_deleted(self):
        h = Harness([item(1)], fetch_ok=False)
        self.assertIn("1 failed", h.make().sync_printer("snapmaker_u1"))
        self.assertEqual(h.deleted, [])
        self.assertFalse(os.path.exists(h.state_file))

    def test_skips_while_printing_or_offline(self):
        for kw, want in (({"state": "printing"}, "printing; later"), ({"online": False}, "offline")):
            h = Harness([item(1)], **kw)
            self.assertEqual(h.make().sync_printer("snapmaker_u1"), want)
            self.assertEqual(h.calls, [])

    def test_delete_off(self):
        h = Harness([item(1)])
        v = h.make()
        v.delete_after = False
        v.sync_printer("snapmaker_u1")
        self.assertEqual(h.deleted, [])

    def test_delete_saved_validates(self):
        h = Harness([])
        v = h.make()
        self.assertEqual(v.delete_saved("snapmaker_u1", "../x")[0], False)
        self.assertEqual(v.delete_saved("nope", "a")[0], False)
        self.assertEqual(h.calls, [])

    def test_sync_all_status(self):
        h = Harness([item(1)], fetch_ok=False)
        v = h.make()
        v.sync_all()
        st = v.status()["printers"]
        self.assertEqual(st["snapmaker_u1"]["failed"], 1)
        self.assertEqual(st["elegoo_cc2"]["result"], "offline")


if __name__ == "__main__":
    unittest.main()
