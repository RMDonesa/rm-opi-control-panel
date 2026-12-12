"""Inverter and battery alarms: detect start and end, keep a history, send alerts once each."""
import logging
import threading
import time
from datetime import datetime, timedelta

from goodwe_local import FAULTS

logger = logging.getLogger(__name__)
CLEAR_AFTER = timedelta(minutes=5)      # a fault that comes and goes stays one alarm
RETRY_SECS, RETRIES = 60, 60            # a brownout often takes the internet down too
GRID_LOSS = "inv:9"

BMS_ERRORS = {
    0: "Charging over-voltage", 1: "Discharging under-voltage", 2: "Cell temperature high",
    3: "Cell temperature low", 4: "Charging over-current", 5: "Discharging over-current",
    6: "Precharge fault", 7: "DC bus fault", 8: "Battery break", 9: "Battery lock",
    10: "Discharging circuit failure", 11: "Charging circuit failure", 12: "Communication failure",
    13: "Cell temperature critically high", 14: "Discharging under-voltage, critical",
    15: "Charging over-voltage, critical",
}
BMS_WARNINGS = {
    0: "Charging voltage high", 1: "Discharging voltage low", 2: "Cell temperature high", 3: "Cell temperature low",
    4: "Charging current high", 5: "Discharging current high", 6: "Communication problem", 7: "System reboot",
    8: "Cell imbalance", 9: "System temperature low", 10: "System temperature very low", 11: "System temperature high",
}
NAMES = {8: "AC current sensor failure", 9: "Grid power lost", 10: "Earth leakage current", 11: "DC bus voltage high",
         14: "Grid phase fault", 15: "Solar input voltage too high", 17: "Grid voltage out of range",
         18: "Insulation failure", 20: "Backup output overloaded", 29: "Grid frequency out of range",
         30: "Inverter memory failure", 31: "Inverter internal communication failure"}
GRID_BITS = {9, 14, 17, 29}             # supply problems, not faults in your own equipment
ADVICE = {
    "inv:9": "The house is running on solar and battery. Keep an eye on the battery level.",
    "inv:10": "Possible leakage to earth. Have the solar wiring and loads checked.",
    "inv:12": "Check the inverter fan and clear the vents.",
    "inv:13": "Check airflow and the fan, and reduce heavy loads.",
    "inv:15": "Solar string voltage is above the limit. Have the string wiring checked before reconnecting.",
    "inv:16": "Check the inverter fan and clear the vents.",
    "inv:17": "The utility voltage is outside limits. It usually returns by itself.",
    "inv:18": "Solar wiring may be leaking to earth, often from a wet or damaged connector. Do not touch the DC wiring.",
    "inv:20": "Turn off some heavy loads on the backup circuits.",
    "inv:29": "The utility frequency is outside limits. It usually returns by itself.",
}


def active_alarms(reading):
    """{code: title} for one local reading, or None when it cannot tell (cloud data)."""
    if reading.get("errors") is None or reading.get("bms_errors") is None:
        return None
    found = {}
    for bit in range(32):
        if reading["errors"] >> bit & 1:
            found[f"inv:{bit}"] = NAMES.get(bit) or FAULTS.get(bit, f"Inverter fault code {bit}")
    if reading["mode"] == 2:
        found.setdefault(GRID_LOSS, NAMES[9])
    if reading["mode"] == 3 and not found:
        found["inv:fault"] = "Inverter stopped with a fault"
    for prefix, field, names in (("bms", "bms_errors", BMS_ERRORS), ("bmsw", "bms_warnings", BMS_WARNINGS)):
        for bit in range(16):
            if (reading.get(field) or 0) >> bit & 1:
                found[f"{prefix}:{bit}"] = "Battery: " + names.get(bit, f"code {bit}")
    return found


def is_warning(code):
    """Battery warnings are listed but do not send alerts; the BMS raises some in normal use."""
    return code.startswith("bmsw:")


def describe(row):
    """Database row -> what the Solar tab shows."""
    return {**row, "advice": ADVICE.get(row["code"], ""), "level": "watch" if is_warning(row["code"]) else "act"}


def _clock(t):
    return t.strftime("%I:%M %p").lstrip("0")


class AlarmTracker:
    def __init__(self, store, alert, now=datetime.now):
        self.store, self.alert, self.now = store, alert, now
        self._open = {a["code"]: a for a in store.alarms(open_only=True)}   # no repeat alert after a restart
        self._missing = {}                                                  # code -> when it was first absent

    def process(self, reading):
        """Call with every reading. Never raises: this runs in the polling thread."""
        try:
            found = active_alarms(reading)
            if found is not None:
                self._update(found, self.now())
        except Exception as exc:
            logger.error("[SOLAR ALARM] Could not process reading: %s", exc)

    def _update(self, found, now):
        for code, title in found.items():
            self._missing.pop(code, None)
            if code not in self._open:
                self._open[code] = self.store.open_alarm(code, title, now)
                logger.warning("[SOLAR ALARM] Started: %s", title)
                if not is_warning(code):
                    self.alert(f"Solar alarm: {title}", f"Started {_clock(now)}. {ADVICE.get(code, '')}".strip(),
                               f"Solar alarm. {title}.", code not in {f"inv:{b}" for b in GRID_BITS})
        for code in [c for c in self._open if c not in found]:
            gone = self._missing.setdefault(code, now)
            if now - gone < CLEAR_AFTER:
                continue
            alarm = self._open[code]
            self.store.close_alarm(alarm["id"], gone)
            del self._open[code], self._missing[code]
            logger.warning("[SOLAR ALARM] Cleared: %s", alarm["title"])
            if not is_warning(code):
                minutes = max(1, int((gone.replace(second=0, microsecond=0) - datetime.strptime(alarm["started"], "%Y-%m-%d %H:%M")).total_seconds() / 60))
                length = f"{minutes} min" if minutes < 120 else f"{minutes / 60:.1f} hours"
                self.alert(f"Solar alarm cleared: {alarm['title']}", f"Ended {_clock(gone)} after about {length}.", None, False)


def send_all(senders, sleep=time.sleep):
    """Run each sender until it works; one without credentials is skipped. Returns names that never got through."""
    waiting = dict(senders)
    for attempt in range(RETRIES):
        for name, send in list(waiting.items()):
            try:
                ok, info = send()
            except Exception as exc:
                ok, info = False, type(exc).__name__
            if ok or str(info).startswith("Set "):
                del waiting[name]
        if not waiting:
            break
        sleep(RETRY_SECS)
    if waiting:
        logger.error("[SOLAR ALARM] Alert not delivered by: %s", ", ".join(waiting))
    return list(waiting)


def background_alert(channels):
    """channels(title, message, spoken, urgent) -> {name: sender}. Returns an alert() that does not block polling."""
    def alert(title, message, spoken, urgent):
        threading.Thread(target=lambda: send_all(channels(title, message, spoken, urgent)), daemon=True).start()
    return alert
