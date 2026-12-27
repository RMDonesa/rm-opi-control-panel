"""Collects readings into 5-minute rows, imports past data and keeps the daily rows current."""
import csv
import logging
import threading
from datetime import datetime, timedelta

import solar_weather
from solar_daily import summarise_day
from solar_store import SAMPLE_COLS, STAMP

logger = logging.getLogger(__name__)
BUCKET_MIN, FLUSH_ROWS = 5, 12      # one write per hour spares the SD card
FULL_DAY = 200                      # of 288 samples
LAST_VALUE = ("e_day", "soh")


def average(readings):
    row = {}
    for key in SAMPLE_COLS:
        values = [r[key] for r in readings if r.get(key) is not None]
        if not values:
            row[key] = None
        elif key == "errors":
            row[key] = 0
            for v in values:
                row[key] |= v
        else:
            row[key] = values[-1] if key in LAST_VALUE else round(sum(values) / len(values), 2)
    return row


def parse_csv(lines):
    """Rows of solar_data.csv. All-zero rows are failed reads from the old client, so they are dropped."""
    for row in csv.reader(line.replace("\x00", "") for line in lines):
        try:
            t = datetime.strptime(row[0].strip(), STAMP)
            pv, soc, batt, grid, load = (float(v) for v in row[1:6])
        except (ValueError, IndexError):
            continue
        if pv == batt == load == 0:
            continue
        temps = [float(v) if v.strip() not in ("", "None", "0.0") else None for v in row[9:11]] + [None, None]
        yield {"t": t, "pv_w": pv, "soc": soc, "batt_w": batt, "grid_w": grid, "load_w": load,
               "inv_temp": temps[0], "bms_temp": temps[1]}


def curve_samples(curve):
    """SEMS+ one-minute day curve -> 5-minute samples (its pBat is positive when discharging)."""
    by = {item: {p["tp"]: p["power"] for p in points if p.get("power") is not None} for item, points in curve.items()}
    for stamp, kw in by.get("pSystem", {}).items():
        t = datetime.strptime(stamp, "%Y-%m-%d %H:%M:%S")
        if t.minute % BUCKET_MIN == 0:
            batt = by.get("pBat", {}).get(stamp)
            yield {"t": t, "pv_w": float(kw) * 1000, "soc": by.get("soc", {}).get(stamp),
                   "batt_w": None if batt is None else -float(batt) * 1000}


class Recorder:
    def __init__(self, store, now=datetime.now):
        self.store, self.now = store, now
        self._lock = threading.Lock()
        self._bucket, self._readings, self._rows = None, [], []

    def add(self, reading):
        t = self.now()
        bucket = t.replace(minute=t.minute - t.minute % BUCKET_MIN, second=0, microsecond=0)
        with self._lock:
            if bucket != self._bucket:
                self._close_bucket()
                self._bucket = bucket
            self._readings.append(reading)
            full = len(self._rows) >= FLUSH_ROWS
        if full:
            self.flush()

    def _close_bucket(self):
        if self._readings:
            self._rows.append({"t": self._bucket, **average(self._readings)})
            self._readings = []

    def pending_samples(self):
        """Snapshot of unflushed 5-minute rows (including the in-progress bucket), without disk writes."""
        with self._lock:
            rows = [dict(r) for r in self._rows]
            if self._bucket is not None and self._readings:
                rows.append({"t": self._bucket, **average(self._readings)})
        return rows

    def flush(self, closing=False):
        with self._lock:
            if closing:
                self._close_bucket()
            rows, self._rows = self._rows, []
        if not rows:
            return
        try:
            self.store.add_samples(rows)
        except Exception as exc:
            logger.error("[SOLAR METRICS] Save failed, will retry: %s", exc)
            with self._lock:
                self._rows[:0] = rows

    def rollup(self, dates):
        for date in dates:
            samples = self.store.day_samples(date)
            if samples:
                self.store.save_daily(summarise_day(date, samples, self.store.weather(date)))

    def import_history(self, csv_path):
        """First run only: load the old CSV and its weather."""
        with open(csv_path, encoding="utf-8", errors="replace") as f:
            self.store.add_samples(parse_csv(f))
        days = sorted(self.store.sample_days())
        if days:
            self.store.save_weather(solar_weather.fetch_history(days[0], days[-1]))
            self.rollup(days)
        return len(days)

    def fill_gaps(self, cloud, days_back):
        """Fetch days the Pi missed from GoodWe's cloud, which keeps about 7 weeks."""
        have, today, filled = self.store.sample_days(), self.now().date(), []
        for back in range(1, days_back + 1):
            date = (today - timedelta(days=back)).isoformat()
            if have.get(date, 0) < FULL_DAY:
                samples = list(curve_samples(cloud.get_day_curve(date)))
                if samples:
                    self.store.add_samples(samples)
                    filled.append(date)
        missing = [d for d in filled if d not in self.store.weather_dates()]
        if missing:
            self.store.save_weather(solar_weather.fetch_history(min(missing), max(missing)))
        self.rollup(filled)
        return filled
