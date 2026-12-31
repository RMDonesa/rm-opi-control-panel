"""Remembers each Wi-Fi device's last signal on every access point.

The router only knows the signal where a device is connected now, so "is the other one better?"
can only be answered from the last time the device was there.
"""
import json
import os
import threading
import time

KEEP_SECONDS = 7 * 86400
SAVE_SECONDS = 1800  # the SD card is written at most this often


class Seen:
    def __init__(self, path, clock=time.time):
        self.path, self.clock = path, clock
        self.lock = threading.Lock()
        self.saved_at = 0
        try:
            with open(path) as f:
                self.data = {m: {sn: [int(s[0]), float(s[1])] for sn, s in aps.items()}
                             for m, aps in json.load(f).items()}
        except (OSError, ValueError, TypeError, IndexError, AttributeError):
            self.data = {}  # only a comfort: start again

    def update(self, view):
        """Notes the signals in an overview and adds `elsewhere` to its users."""
        now = self.clock()
        names = {ap["sn"]: ap["name"] for ap in view["access_points"]}
        with self.lock:
            for ap in view["access_points"]:
                for u in ap["users"]:
                    if u["signal"] is None or not u["mac"]:
                        continue
                    aps = self.data.setdefault(u["mac"].lower(), {})
                    aps[ap["sn"]] = [u["signal"], now]
                    others = [(s[0], sn, s[1]) for sn, s in aps.items()
                              if sn != ap["sn"] and sn in names and now - s[1] < KEEP_SECONDS]
                    if others:
                        dbm, sn, at = max(others)
                        u["elsewhere"] = {"name": names[sn], "signal": dbm, "age": int(now - at)}
            if now - self.saved_at >= SAVE_SECONDS:
                self.saved_at = now
                self._save(now)
        return view

    def _save(self, now):
        fresh = {m: {sn: s for sn, s in aps.items() if now - s[1] < KEEP_SECONDS} for m, aps in self.data.items()}
        self.data = {m: aps for m, aps in fresh.items() if aps}
        try:
            os.makedirs(os.path.dirname(self.path), exist_ok=True)
            with open(self.path + ".tmp", "w") as f:
                json.dump(self.data, f)
            os.replace(self.path + ".tmp", self.path)
        except OSError:
            pass
