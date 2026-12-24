"""SQLite storage for solar metrics: solar/solar_metrics.db (in the weekly NAS/OneDrive backup)."""
import json
import os
import sqlite3
import threading
from contextlib import closing
from datetime import datetime, timedelta

STAMP = "%Y-%m-%d %H:%M"
SAMPLE_COLS = ("pv_w", "soc", "batt_w", "grid_w", "load_w", "m1_v", "m1_a", "m1_w", "m2_v", "m2_a", "m2_w",
               "s1_a", "s2_a", "vac", "freq", "inv_temp", "bms_temp", "soh", "errors", "e_day")
DAILY_COLS = ("kwh", "peak_w", "peak_at", "expected_kwh", "clear_index", "clear_samples", "m1_share", "s1_share",
              "throttled_min", "rain_mm", "cloud_pct", "inv_temp_max", "bms_temp_max", "vac_min", "vac_max",
              "grid_bad_min", "errors", "soh", "samples")
KEEP_SAMPLE_DAYS = 400


class SolarStore:
    def __init__(self, path):
        self.path, self._lock = path, threading.Lock()
        self.sample_writes = 0  # grows with every add_samples, so readers know when to look again
        with self._open() as db:
            db.execute(f"CREATE TABLE IF NOT EXISTS samples (t TEXT PRIMARY KEY, {', '.join(SAMPLE_COLS)}) WITHOUT ROWID")
            db.execute(f"CREATE TABLE IF NOT EXISTS daily (date TEXT PRIMARY KEY, {', '.join(DAILY_COLS)}) WITHOUT ROWID")
            db.execute("CREATE TABLE IF NOT EXISTS weather (date TEXT PRIMARY KEY, payload TEXT) WITHOUT ROWID")
            db.execute("CREATE TABLE IF NOT EXISTS cleaning_events (id INTEGER PRIMARY KEY, date TEXT, notes TEXT)")
            db.execute("CREATE TABLE IF NOT EXISTS status_log (t TEXT, badge TEXT, advice TEXT)")
            db.execute("CREATE TABLE IF NOT EXISTS alarms (id INTEGER PRIMARY KEY, code TEXT, title TEXT, started TEXT, ended TEXT)")
            db.execute("CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT)")

    def _open(self):
        """Locked connection that commits on success and always closes."""
        return _Session(self.path, self._lock)

    def add_samples(self, samples):
        """Existing rows win, so an import never overwrites live data."""
        rows = [[s["t"].strftime(STAMP)] + [s.get(c) for c in SAMPLE_COLS] for s in samples]
        with self._open() as db:
            db.executemany(f"INSERT OR IGNORE INTO samples VALUES ({','.join('?' * (len(SAMPLE_COLS) + 1))})", rows)
        self.sample_writes += 1

    def day_samples(self, date):
        with self._open() as db:
            rows = db.execute("SELECT * FROM samples WHERE t >= ? AND t < ? ORDER BY t", (date, date + "~")).fetchall()
        return [{**dict(r), "t": datetime.strptime(r["t"], STAMP)} for r in rows]

    def recent_samples(self, start_date, end_date):
        """Lightweight (t, pv_w, soc, batt_w, load_w) rows for [start_date, end_date)."""
        with self._open() as db:
            rows = db.execute(
                "SELECT t, pv_w, soc, batt_w, load_w FROM samples WHERE t >= ? AND t < ? ORDER BY t",
                (start_date, end_date),
            ).fetchall()
        return [{**dict(r), "t": datetime.strptime(r["t"], STAMP)} for r in rows]

    def sample_days(self):
        """{date: number of samples}"""
        with self._open() as db:
            return dict(tuple(r) for r in db.execute("SELECT substr(t, 1, 10), COUNT(*) FROM samples GROUP BY 1"))

    def prune(self, now):
        with self._open() as db:
            db.execute("DELETE FROM samples WHERE t < ?", ((now - timedelta(days=KEEP_SAMPLE_DAYS)).strftime(STAMP),))

    def save_daily(self, row):
        with self._open() as db:
            db.execute(f"INSERT OR REPLACE INTO daily VALUES ({','.join('?' * (len(DAILY_COLS) + 1))})",
                       [row["date"]] + [row.get(c) for c in DAILY_COLS])

    def daily(self, since=""):
        with self._open() as db:
            return [dict(r) for r in db.execute("SELECT * FROM daily WHERE date >= ? ORDER BY date", (since,))]

    def save_weather(self, days):
        with self._open() as db:
            db.executemany("INSERT OR REPLACE INTO weather VALUES (?, ?)", [(d, json.dumps(w)) for d, w in days.items()])

    def weather(self, date):
        with self._open() as db:
            row = db.execute("SELECT payload FROM weather WHERE date = ?", (date,)).fetchone()
        return json.loads(row[0]) if row else None

    def weather_dates(self):
        with self._open() as db:
            return {r[0] for r in db.execute("SELECT date FROM weather")}

    def cleanings(self):
        with self._open() as db:
            return [dict(r) for r in db.execute("SELECT id, date, notes FROM cleaning_events ORDER BY date")]

    def add_cleaning(self, date, notes):
        with self._open() as db:
            return db.execute("INSERT INTO cleaning_events (date, notes) VALUES (?, ?)", (date, notes)).lastrowid

    def delete_cleaning(self, event_id):
        with self._open() as db:
            return db.execute("DELETE FROM cleaning_events WHERE id = ?", (event_id,)).rowcount > 0

    def log_status(self, now, badge, advice):
        with self._open() as db:
            last = db.execute("SELECT badge FROM status_log ORDER BY rowid DESC LIMIT 1").fetchone()
            if not last or last[0] != badge:
                db.execute("INSERT INTO status_log VALUES (?, ?, ?)", (now.strftime(STAMP), badge, advice))

    def alarms(self, open_only=False, limit=50):
        where = "WHERE ended IS NULL" if open_only else ""
        with self._open() as db:
            return [dict(r) for r in db.execute(f"SELECT * FROM alarms {where} ORDER BY started DESC, id DESC LIMIT ?", (limit,))]

    def open_alarm(self, code, title, now):
        row = {"code": code, "title": title, "started": now.strftime(STAMP), "ended": None}
        with self._open() as db:
            row["id"] = db.execute("INSERT INTO alarms (code, title, started) VALUES (?, ?, ?)",
                                   (code, title, row["started"])).lastrowid
        return row

    def close_alarm(self, alarm_id, when):
        with self._open() as db:
            db.execute("UPDATE alarms SET ended = ? WHERE id = ?", (when.strftime(STAMP), alarm_id))

    def meta(self, key, value=None):
        with self._open() as db:
            if value is not None:
                db.execute("INSERT OR REPLACE INTO meta VALUES (?, ?)", (key, value))
                return value
            row = db.execute("SELECT value FROM meta WHERE key = ?", (key,)).fetchone()
        return row[0] if row else None

    def backup(self):
        """Consistent copy next to the database, so the weekly tar never holds a half-written file."""
        target = self.path.replace(".db", "_backup.db")
        with self._lock, closing(sqlite3.connect(self.path)) as src, closing(sqlite3.connect(target + ".tmp")) as dst:
            src.backup(dst)
        os.replace(target + ".tmp", target)
        return target


class _Session:
    def __init__(self, path, lock):
        self.path, self.lock = path, lock

    def __enter__(self):
        self.lock.acquire()
        try:
            self.db = sqlite3.connect(self.path, timeout=10)
            self.db.row_factory = sqlite3.Row
            return self.db
        except Exception:
            self.lock.release()
            raise

    def __exit__(self, kind, *_):
        try:
            if kind is None:
                self.db.commit()
            self.db.close()
        finally:
            self.lock.release()
