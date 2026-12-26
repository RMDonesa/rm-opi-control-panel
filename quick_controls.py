"""On/off state of the Home quick controls, read from the devices over the LAN.

Read-only: switching stays in /send_tuya_command. Only devices the admin assigned to
Quick controls are read, and readings are shared so many open phones cost one read.
"""
import json
import threading
import time
from concurrent.futures import ThreadPoolExecutor

from flask import jsonify, request

GOOD_FOR = 8      # seconds a reading is shared
OFFLINE_FOR = 30  # a silent device is slow to ask, so ask it less often
TIMEOUT = 1.5


def read_device(device):
    """The device's dps as a dict, or None when it does not answer."""
    import tinytuya
    dev = tinytuya.OutletDevice(device["id"], device["ip"], device["key"],
                                connection_retry_limit=1, connection_retry_delay=0)
    dev.set_version(float(device.get("version") or 3.3))
    dev.set_socketTimeout(TIMEOUT)
    reply = dev.status()
    dps = reply.get("dps") if isinstance(reply, dict) else None
    return dps if isinstance(dps, dict) else None


class QuickControls:
    def __init__(self, devices_file, load_settings, read=read_device, clock=time.monotonic):
        self.devices_file, self.load_settings = devices_file, load_settings
        self.read, self.clock = read, clock
        self._seen = {}   # device id -> (time read, dps or None)
        self._locks = {}  # one conversation at a time per device
        self._guard = threading.Lock()

    def _dps(self, device_id, device, fresh):
        with self._guard:
            lock = self._locks.setdefault(device_id, threading.Lock())
        with lock:
            seen = self._seen.get(device_id)
            if seen and not fresh:
                if self.clock() - seen[0] < (OFFLINE_FOR if seen[1] is None else GOOD_FOR):
                    return seen[1]
            dps = None
            if device and device.get("ip") and device.get("key"):
                try:
                    dps = self.read(device)
                except Exception:
                    dps = None
            self._seen[device_id] = (self.clock(), dps)
            return dps

    def states(self, fresh_id=None):
        """[{id, dp, on}] for the assigned switches; with fresh_id, that device only, read now."""
        wanted = [d for d in (self.load_settings() or {}).get("member_tuya_devices") or []
                  if isinstance(d, dict) and d.get("id") and (not fresh_id or d["id"] == fresh_id)]
        ids = list(dict.fromkeys(d["id"] for d in wanted))
        if not ids:
            return []
        try:
            with open(self.devices_file, encoding="utf-8") as f:
                known = {d.get("id"): d for d in json.load(f) if isinstance(d, dict)}
        except (OSError, ValueError):
            known = {}

        def one(device_id):
            return self._dps(device_id, known.get(device_id), bool(fresh_id))

        if len(ids) == 1:
            dps = {ids[0]: one(ids[0])}
        else:
            with ThreadPoolExecutor(max_workers=min(6, len(ids))) as pool:
                dps = dict(zip(ids, pool.map(one, ids)))
        out = []
        for d in wanted:
            value = (dps[d["id"]] or {}).get(str(d.get("dp")))
            out.append({"id": d["id"], "dp": d.get("dp"), "on": value if isinstance(value, bool) else None})
        return out


def setup(app, devices_file, load_settings):
    controls = QuickControls(devices_file, load_settings)

    @app.route("/api/quick_controls", methods=["GET"])
    def quick_controls_state():
        reply = jsonify({"status": "success", "states": controls.states(request.args.get("fresh"))})
        reply.headers["Cache-Control"] = "no-store"
        return reply

    return controls
