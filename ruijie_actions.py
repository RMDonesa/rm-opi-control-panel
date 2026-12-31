"""Reconnect a Wi-Fi device and restart an access point (Ruijie). Admin only, from app.py.

The router has no "kick" for normal users, so reconnect = put the device on the Wi-Fi blocklist
for a few seconds, then take it off. The release is saved to disk before the block is sent and is
retried until the router's own list shows the device is gone, also after a dashboard restart.
"""
import glob
import json
import logging
import os
import threading
import time

from ruijie_wifi import RuijieError

logger = logging.getLogger(__name__)
BLOCK_SECONDS = 15
LATE_SECONDS = 90          # still blocked this long: tell the user
WATCH_SECONDS = 60         # a block whose answer was lost may still arrive this late
RESTART_GAP = 300          # an access point needs a few minutes to come back
WRITE_TIMEOUT = 20
BLOCKLIST = "wirelessMacFilter"


def own_macs():
    """This machine must never block itself: it could not send the release."""
    macs = set()
    for path in glob.glob("/sys/class/net/*/address"):
        try:
            with open(path) as f:
                macs.add(f.read().strip().lower())
        except OSError:
            pass
    return macs


def _check(reply):
    """The router answers a refused write with HTTP 200 and a reason inside."""
    if isinstance(reply, dict):
        rcode = str(reply.get("rcode") or "").strip("0")
        if rcode or reply.get("err"):
            raise RuijieError("refused", f"The router refused it (code {reply.get('rcode') or 'unknown'})")


class Actions:
    def __init__(self, client, path, own=own_macs, clock=time.time):
        self.client, self.path, self.own, self.clock = client, path, own, clock
        self.lock = threading.Lock()   # one change at a time
        self.wake = threading.Event()
        self.restarted = {}            # serial number -> time
        try:
            with open(path) as f:
                self.pending = {str(m): {"name": str(p["name"]), "until": float(p["until"])}
                                for m, p in json.load(f).items()}
        except FileNotFoundError:
            self.pending = {}
        except (OSError, ValueError, TypeError, KeyError, AttributeError):
            logger.exception("[RUIJIE] Could not read the list of devices to release")
            self.pending = {}

    def _save(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        temp = f"{self.path}.tmp"
        with open(temp, "w") as f:
            json.dump(self.pending, f)
            f.flush()
            os.fsync(f.fileno())
        os.replace(temp, self.path)

    def _blocked(self):
        """(list type, {mac: mac as the router writes it})"""
        data = self.client.call("acConfig.get", BLOCKLIST)
        if not isinstance(data, dict) or not isinstance(data.get("macList"), list):
            raise RuijieError("offline", "The router did not send its blocklist")
        rows = data["macList"] + (data.get("axMacList") or [])
        return data.get("type"), {str(r.get("mac", "")).lower(): r["mac"] for r in rows if r.get("mac")}

    def reconnect(self, mac):
        mac = str(mac or "").strip().lower()
        with self.lock:
            if mac in self.pending:
                raise RuijieError("busy", "This device is already reconnecting.")
            view = self.client.overview()
            users = [u for ap in view["access_points"] for u in ap["users"]] + view["other_users"]
            user = next((u for u in users if u["mac"].lower() == mac), None)
            if not user:
                raise RuijieError("gone", "This device is no longer connected.")
            if user["wired"]:
                raise RuijieError("wired", "Only Wi-Fi devices can be reconnected.")
            if mac in self.own():
                raise RuijieError("own", "This is the dashboard itself, so it can't be disconnected.")
            kind, blocked = self._blocked()
            if kind != "deny":
                raise RuijieError("refused", "The router uses an allow list, so reconnect is switched off.")
            if mac in blocked:
                raise RuijieError("refused", "This device is on the router's blocklist already.")
            name = user["name"] or user["ip"] or mac
            self.pending[mac] = {"name": name, "until": self.clock() + BLOCK_SECONDS}
            try:
                self._save()
            except OSError:
                del self.pending[mac]
                raise RuijieError("disk", "Could not save the release, so nothing was sent.") from None
            self.wake.set()
            # From here the release stays planned whatever happens: a lost answer may still be a block.
            _check(self.client.call("acConfig.add", BLOCKLIST, {"mac": user["mac"], "name": name, "type": "deny"},
                                    timeout=WRITE_TIMEOUT))
            self.pending[mac]["sure"] = True  # in memory only: after a restart, watch the longer time
            logger.info("[RUIJIE] Reconnecting a device")
            return {"name": name, "seconds": BLOCK_SECONDS}

    def release_due(self):
        """Takes devices off the blocklist. One that is not on it (any more) is done."""
        with self.lock:
            due = [m for m, p in self.pending.items() if p["until"] <= self.clock()]
            if not due:
                return
            _, blocked = self._blocked()
            wanted = [blocked[m] for m in due if m in blocked]
            if wanted:
                _check(self.client.call("acConfig.del", BLOCKLIST, {"macList": wanted, "type": "deny"},
                                        timeout=WRITE_TIMEOUT))
                _, blocked = self._blocked()
            for m in due:
                p = self.pending[m]
                if m not in blocked and (p.get("sure") or self.clock() - p["until"] >= WATCH_SECONDS):
                    del self.pending[m]
            self._save()

    def restart(self, sn):
        with self.lock:
            if self.pending:
                raise RuijieError("busy", "A device is still reconnecting. Try again in a moment.")
            ap = next((a for a in self.client.overview()["access_points"] if a["sn"] and a["sn"] == sn), None)
            if not ap:
                raise RuijieError("gone", "This access point is not on the router's list.")
            if not ap["online"]:
                raise RuijieError("gone", f"{ap['name']} is offline.")
            if self.clock() - self.restarted.get(sn, 0) < RESTART_GAP:
                raise RuijieError("busy", f"{ap['name']} was restarted less than 5 minutes ago.")
            self.restarted[sn] = self.clock()
            try:
                _check(self.client.call("devSta.set", "devReboot", {"sn": [sn]}, timeout=WRITE_TIMEOUT))
            except RuijieError as e:
                if e.code == "refused":
                    del self.restarted[sn]
                raise
            logger.info("[RUIJIE] Restarting %s", ap["name"])
            return {"name": ap["name"]}

    def status(self):
        now = self.clock()
        return {"reconnecting": [{"mac": m, "name": p["name"], "late": now - p["until"] > LATE_SECONDS}
                                 for m, p in list(self.pending.items())],
                "restarting": [sn for sn, at in list(self.restarted.items()) if now - at < RESTART_GAP]}

    def run(self, sample, every=300):
        """Background loop: releases devices, and every 5 minutes lets `sample` note the signals."""
        next_sample = 0
        while True:
            self.wake.clear()
            try:
                self.release_due()
            except Exception as e:  # must live on: a device may be waiting for its release
                logger.warning("[RUIJIE] Release failed, trying again: %s", e)
            if time.monotonic() >= next_sample:
                next_sample = time.monotonic() + every
                try:
                    sample()
                except Exception as e:
                    logger.debug("[RUIJIE] No signal sample: %s", e)
            self.wake.wait(5 if self.pending else max(1, next_sample - time.monotonic()))
