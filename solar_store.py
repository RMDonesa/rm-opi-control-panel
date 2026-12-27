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
              "grid_bad_min", "errors", "soh", "samples", "self_kwh", "grid_import_kwh")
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
            db.execute("CREATE TABLE IF NOT EXISTS alarms (id INTEGER PRIMARY KEY, code TEXT, title TEXT, started TEXT, ended TEXT, source TEXT DEFAULT 'local', external_id TEXT)")
            db.execute("CREATE TABLE IF NOT EXISTS electricity_rates (month TEXT PRIMARY KEY, php_per_kwh REAL NOT NULL, note TEXT, source TEXT DEFAULT 'manual') WITHOUT ROWID")
            db.execute("CREATE TABLE IF NOT EXISTS cloud_daily (date TEXT PRIMARY KEY, pv_kwh REAL, load_kwh REAL, self_kwh REAL, grid_import_kwh REAL, grid_export_kwh REAL, batt_charge_kwh REAL, batt_discharge_kwh REAL) WITHOUT ROWID")
            db.execute("CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT)")
            have = {r[1] for r in db.execute("PRAGMA table_info(daily)")}
            for col in DAILY_COLS:
                if col not in have:
                    db.execute(f"ALTER TABLE daily ADD COLUMN {col}")
            rate_cols = {r[1] for r in db.execute("PRAGMA table_info(electricity_rates)")}
            if "source" not in rate_cols:
                db.execute("ALTER TABLE electricity_rates ADD COLUMN source TEXT DEFAULT 'manual'")
            alarm_cols = {r[1] for r in db.execute("PRAGMA table_info(alarms)")}
            if "source" not in alarm_cols:
                db.execute("ALTER TABLE alarms ADD COLUMN source TEXT DEFAULT 'local'")
            if "external_id" not in alarm_cols:
                db.execute("ALTER TABLE alarms ADD COLUMN external_id TEXT")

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

    def flow_samples(self, start_date="", end_date="~"):
        """(t, load_w, grid_w) rows for self-consumption integration and backfill."""
        with self._open() as db:
            rows = db.execute(
                "SELECT t, load_w, grid_w FROM samples WHERE t >= ? AND t < ? AND load_w IS NOT NULL AND grid_w IS NOT NULL ORDER BY t",
                (start_date, end_date),
            ).fetchall()
        return [{"t": datetime.strptime(r["t"], STAMP), "load_w": r["load_w"], "grid_w": r["grid_w"]} for r in rows]

    def samples_between(self, start_stamp, end_stamp):
        """(t, soc, load_w, grid_w, pv_w, batt_w) rows with start_stamp <= t < end_stamp."""
        with self._open() as db:
            rows = db.execute(
                "SELECT t, soc, load_w, grid_w, pv_w, batt_w FROM samples WHERE t >= ? AND t < ? ORDER BY t",
                (start_stamp, end_stamp),
            ).fetchall()
        return [{**dict(r), "t": datetime.strptime(r["t"], STAMP)} for r in rows]

    def sample_days(self):
        """{date: number of samples}"""
        with self._open() as db:
            return dict(tuple(r) for r in db.execute("SELECT substr(t, 1, 10), COUNT(*) FROM samples GROUP BY 1"))

    def sample_date_bounds(self):
        """(oldest_date, newest_date) in samples as 'YYYY-MM-DD', or (None, None)."""
        with self._open() as db:
            row = db.execute("SELECT substr(MIN(t), 1, 10), substr(MAX(t), 1, 10) FROM samples").fetchone()
        return (row[0], row[1]) if row else (None, None)

    def prune(self, now):
        with self._open() as db:
            db.execute("DELETE FROM samples WHERE t < ?", ((now - timedelta(days=KEEP_SAMPLE_DAYS)).strftime(STAMP),))

    def save_daily(self, row):
        cols = ("date",) + DAILY_COLS
        with self._open() as db:
            db.execute(f"INSERT OR REPLACE INTO daily ({', '.join(cols)}) VALUES ({','.join('?' * len(cols))})",
                       [row["date"]] + [row.get(c) for c in DAILY_COLS])

    def update_daily_flows(self, rows):
        """Batch-update (self_kwh, grid_import_kwh, date) on existing daily rows."""
        with self._open() as db:
            db.executemany("UPDATE daily SET self_kwh = ?, grid_import_kwh = ? WHERE date = ?", rows)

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

    def alarms_by_codes(self, codes, limit=None):
        codes = tuple(codes)
        if not codes:
            return []
        marks = ",".join("?" * len(codes))
        sql = f"SELECT * FROM alarms WHERE code IN ({marks}) ORDER BY started DESC, id DESC"
        params = codes if limit is None else (*codes, limit)
        if limit is not None:
            sql += " LIMIT ?"
        with self._open() as db:
            return [dict(r) for r in db.execute(sql, params)]

    def rates(self):
        with self._open() as db:
            return [dict(r) for r in db.execute(
                "SELECT month, php_per_kwh, note, COALESCE(source, 'manual') AS source FROM electricity_rates ORDER BY month"
            )]

    def save_rate(self, month, php_per_kwh, note="", source="manual"):
        with self._open() as db:
            db.execute("INSERT OR REPLACE INTO electricity_rates (month, php_per_kwh, note, source) VALUES (?, ?, ?, ?)",
                       (month, php_per_kwh, note, source))

    def upsert_auto_rates(self, rows):
        """Insert or update auto-fetched (month, php_per_kwh, note) rows; never overwrite manual entries."""
        saved, skipped = 0, 0
        with self._open() as db:
            existing = {r[0]: (r[1], r[2] or "manual")
                        for r in db.execute("SELECT month, php_per_kwh, source FROM electricity_rates")}
            for month, rate, note in rows:
                prev = existing.get(month)
                if prev and prev[1] != "auto":
                    skipped += 1
                    continue
                db.execute(
                    "INSERT OR REPLACE INTO electricity_rates (month, php_per_kwh, note, source) VALUES (?, ?, ?, 'auto')",
                    (month, rate, note),
                )
                saved += 1
        return saved, skipped

    def delete_rate(self, month):
        with self._open() as db:
            return db.execute("DELETE FROM electricity_rates WHERE month = ?", (month,)).rowcount > 0

    def open_alarm(self, code, title, now):
        row = {"code": code, "title": title, "started": now.strftime(STAMP), "ended": None}
        with self._open() as db:
            row["id"] = db.execute("INSERT INTO alarms (code, title, started) VALUES (?, ?, ?)",
                                   (code, title, row["started"])).lastrowid
        return row

    def close_alarm(self, alarm_id, when):
        with self._open() as db:
            db.execute("UPDATE alarms SET ended = ? WHERE id = ?", (when.strftime(STAMP), alarm_id))

    def import_cloud_alarms(self, rows, match_window_min=5):
        """Insert cloud alarms deduplicated by external_id or same code within +/-match_window_min."""
        added, updated = 0, 0
        with self._open() as db:
            existing = [dict(r) for r in db.execute("SELECT id, code, started, ended, external_id FROM alarms")]
            by_ext = {r["external_id"]: r for r in existing if r.get("external_id")}
            by_code = {}
            for r in existing:
                try:
                    by_code.setdefault(r["code"], []).append((datetime.strptime(r["started"], STAMP), r))
                except (TypeError, ValueError):
                    pass
            for item in rows:
                ext = item.get("external_id")
                if ext and ext in by_ext:
                    prev = by_ext[ext]
                    if prev.get("ended") is None and item.get("ended"):
                        db.execute("UPDATE alarms SET ended = ? WHERE id = ?", (item["ended"], prev["id"]))
                        prev["ended"] = item["ended"]
                        updated += 1
                    continue
                try:
                    st = datetime.strptime(item["started"], STAMP)
                except (TypeError, ValueError):
                    continue
                near = any(abs((st - t).total_seconds()) <= match_window_min * 60 for t, _ in by_code.get(item["code"], ()))
                if near:
                    continue
                cur = db.execute(
                    "INSERT INTO alarms (code, title, started, ended, source, external_id) VALUES (?, ?, ?, ?, 'cloud', ?)",
                    (item["code"], item["title"], item["started"], item.get("ended"), ext),
                )
                rec = {"id": cur.lastrowid, "code": item["code"], "started": item["started"],
                       "ended": item.get("ended"), "external_id": ext}
                if ext:
                    by_ext[ext] = rec
                by_code.setdefault(item["code"], []).append((st, rec))
                added += 1
        return added, updated

    def save_cloud_daily(self, rows):
        cols = ("date", "pv_kwh", "load_kwh", "self_kwh", "grid_import_kwh", "grid_export_kwh", "batt_charge_kwh", "batt_discharge_kwh")
        with self._open() as db:
            db.executemany(
                f"INSERT OR REPLACE INTO cloud_daily ({', '.join(cols)}) VALUES ({','.join('?' * len(cols))})",
                [[r.get(c) for c in cols] for r in rows],
            )

    def cloud_daily(self, since=""):
        with self._open() as db:
            return [dict(r) for r in db.execute("SELECT * FROM cloud_daily WHERE date >= ? ORDER BY date", (since,))]

    def fill_daily_from_cloud(self, rows, today_iso):
        """Fill missing past daily rows (or NULL self_kwh) from cloud_daily without overwriting local data."""
        filled = 0
        with self._open() as db:
            existing = {r[0]: r[1] for r in db.execute("SELECT date, self_kwh FROM daily")}
            for r in rows:
                d, sk = r.get("date"), r.get("self_kwh")
                if not d or d >= today_iso or sk is None:
                    continue
                gk = r.get("grid_import_kwh") or 0.0
                if d not in existing:
                    db.execute(
                        "INSERT INTO daily (date, kwh, self_kwh, grid_import_kwh, samples) VALUES (?, ?, ?, ?, 0)",
                        (d, r.get("pv_kwh"), sk, gk),
                    )
                    existing[d] = sk
                    filled += 1
                elif existing[d] is None:
                    db.execute("UPDATE daily SET self_kwh = ?, grid_import_kwh = ? WHERE date = ?", (sk, gk, d))
                    existing[d] = sk
                    filled += 1
        return filled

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
