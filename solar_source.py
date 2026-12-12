"""Where live solar readings come from: the inverter on the LAN first, GoodWe's cloud second.

get_station_data() returns the same shape DirectSEMS does, so the polling loop and its voice
alerts in app.py work the same with either source. A failed read is never turned into 0 W.
"""
import logging
import threading
import time

logger = logging.getLogger(__name__)
MAX_LOCAL_AGE = 180  # seconds: three missed one-minute polls


def _watts(text):
    return float(str(text).replace("(W)", "").strip() or 0)


def from_station(station):
    """Cloud station data -> flat reading. Values the cloud did not send become None.
    MPPT power stays None: the cloud may split it differently, which would look like a wiring fault."""
    inv, flow = station["inverter"][0], station["powerflow"]
    d, full = inv["d"], inv.get("invert_full", {})
    batteries = full.get("more_batterys") or [{}]
    return {
        "pv_w": _watts(flow["pv"]), "batt_w": _watts(flow["battery"]) * flow.get("betteryStatus", 0),
        "grid_w": _watts(flow["grid"]), "load_w": _watts(flow["load"]), "soc": float(flow["soc"]),
        "m1_v": d.get("vpv1"), "m1_a": d.get("ipv1"), "m1_w": None,
        "m2_v": d.get("vpv2"), "m2_a": d.get("ipv2"), "m2_w": None, "s1_a": None, "s2_a": None,
        "vac": d.get("vac1") or None, "freq": d.get("fac1") or None, "inv_temp": d.get("innerTemp") or None,
        "bms_temp": batteries[0].get("bms_temperature") or None, "soh": None, "errors": None,
        "e_day": d.get("eDay"),
    }


class SolarSource:
    def __init__(self, local, cloud, record, clock=time.time):
        self.local, self.cloud, self.record, self.clock = local, cloud, record, clock
        self._lock = threading.Lock()
        self._latest, self._latest_at = None, 0
        self._source, self._source_at = None, 0

    def poll_local(self):
        """One local read; True when it worked."""
        if self.local is None:
            return False
        try:
            reading = self.local.read()
        except Exception as exc:
            logger.info("[SOLAR] Local inverter read failed: %s", exc)
            return False
        with self._lock:
            self._latest, self._latest_at = reading, self.clock()
            self._source, self._source_at = "local", self._latest_at
        self.record(reading)
        return True

    def get_station_data(self):
        with self._lock:
            fresh = self._latest is not None and self.clock() - self._latest_at <= MAX_LOCAL_AGE
            reading = self._latest
        if fresh:
            return self._station(reading)
        station = self.cloud.get_station_data()
        if not station:
            return None
        with self._lock:
            self._source, self._source_at = "cloud", self.clock()
        self.record(from_station(station))
        return station

    def status(self):
        with self._lock:
            age = round(self.clock() - self._source_at) if self._source else None
            return {"source": self._source, "age_s": age}

    @staticmethod
    def _station(r):
        sign = (r["batt_w"] > 0) - (r["batt_w"] < 0)
        return {
            "inverter": [{
                "tempperature": r["inv_temp"],
                "d": {
                    "vac1": r["vac"], "output_current": f"{r['iac']} A", "fac1": r["freq"],
                    "innerTemp": r["inv_temp"], "soc": f"{r['soc']}%", "soh": f"{r['soh']}%",
                    "vpv1": r["m1_v"], "ipv1": r["m1_a"], "vpv2": r["m2_v"], "ipv2": r["m2_a"],
                    "vbatt": r["batt_v"], "ibatt": r["batt_a"], "eDay": r["e_day"],
                    "euseDay": r["e_load_day"], "warning": r["status"], "work_mode": r["status"],
                },
                "invert_full": {
                    "more_batterys": [{"bms_temperature": r["bms_temp"]}], "pbackup": r["backup_w"],
                    "bms_charge_i_max": r["charge_limit"], "bms_discharge_i_max": r["discharge_limit"],
                },
            }],
            "powerflow": {
                "pv": f"{r['pv_w']}(W)", "battery": f"{abs(r['batt_w'])}(W)",
                "bettery": f"{abs(r['batt_w'])}(W)", "betteryStatus": sign,
                "load": f"{r['load_w']}(W)", "grid": f"{r['grid_w']}(W)", "soc": str(r["soc"]),
            },
        }
