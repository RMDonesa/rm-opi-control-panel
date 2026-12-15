"""SQLite storage for the medication reminder (schema from docs/med-reminder/SPEC.md §3).

One connection per call; rows come back as sqlite3.Row. Rows are never deleted:
old medications get active=0 so the dose history stays complete.
"""
import os
import secrets
import sqlite3
from contextlib import contextmanager
from datetime import datetime

DEFAULT_PATH = os.environ.get("MED_DB_PATH", "data/med/med.db")

DEFAULT_ANCHORS = [
    ("breakfast", "Breakfast", "07:00"),
    ("lunch", "Lunch", "12:00"),
    ("dinner", "Dinner", "18:00"),
    ("bedtime", "Bedtime", "21:30"),
]

SCHEMA = """
CREATE TABLE IF NOT EXISTS patient (
  id INTEGER PRIMARY KEY, name TEXT NOT NULL, ntfy_topic TEXT, caregiver_topic TEXT,
  tz TEXT NOT NULL DEFAULT 'Asia/Manila', quiet_start TEXT, quiet_end TEXT, now_key TEXT);
CREATE TABLE IF NOT EXISTS anchor (
  id INTEGER PRIMARY KEY, patient_id INTEGER NOT NULL REFERENCES patient(id),
  key TEXT NOT NULL, label TEXT NOT NULL, time TEXT NOT NULL,
  UNIQUE(patient_id, key));
CREATE TABLE IF NOT EXISTS medication (
  id INTEGER PRIMARY KEY, patient_id INTEGER NOT NULL REFERENCES patient(id),
  generic_name TEXT NOT NULL, brand_name TEXT, nickname TEXT, strength TEXT, form TEXT,
  dose_qty REAL NOT NULL, dose_unit TEXT NOT NULL, route TEXT,
  instructions_verbatim TEXT, prescriber TEXT, rx_date TEXT,
  start_date TEXT NOT NULL, end_date TEXT, active INTEGER NOT NULL DEFAULT 1,
  frequency TEXT NOT NULL,
  meal_rule TEXT NOT NULL DEFAULT 'none', meal_offset_min INTEGER NOT NULL DEFAULT 30,
  missed_cutoff_min INTEGER,
  is_prn INTEGER NOT NULL DEFAULT 0, prn_min_interval_h REAL, prn_max_per_day INTEGER,
  stock_qty REAL, refill_alert_days INTEGER, photo_path TEXT, notes TEXT,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS schedule (
  id INTEGER PRIMARY KEY, medication_id INTEGER NOT NULL REFERENCES medication(id),
  kind TEXT NOT NULL CHECK (kind IN ('anchor','clock','interval')),
  anchor_key TEXT, clock_time TEXT, every_h REAL, first_time TEXT,
  days_mask INTEGER NOT NULL DEFAULT 127);
CREATE TABLE IF NOT EXISTS dose_group (
  id INTEGER PRIMARY KEY, patient_id INTEGER NOT NULL REFERENCES patient(id),
  slot_key TEXT NOT NULL, meal_rule TEXT NOT NULL DEFAULT 'none', label TEXT,
  due_at TEXT NOT NULL, remind_at TEXT NOT NULL, phase TEXT NOT NULL, seq_id TEXT,
  nag_count INTEGER NOT NULL DEFAULT 0, next_action_at TEXT, ate_at TEXT, closed_at TEXT);
CREATE TABLE IF NOT EXISTS dose (
  id INTEGER PRIMARY KEY, group_id INTEGER NOT NULL REFERENCES dose_group(id),
  medication_id INTEGER NOT NULL REFERENCES medication(id), due_at TEXT NOT NULL,
  state TEXT NOT NULL DEFAULT 'scheduled', acted_at TEXT, acted_by_device TEXT);
CREATE TABLE IF NOT EXISTS event (
  id INTEGER PRIMARY KEY, at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  dose_id INTEGER, group_id INTEGER, medication_id INTEGER, kind TEXT NOT NULL, detail TEXT);
CREATE TABLE IF NOT EXISTS token (
  id TEXT PRIMARY KEY, group_id INTEGER NOT NULL, action TEXT NOT NULL,
  expires_at TEXT NOT NULL, used_at TEXT);
"""


@contextmanager
def connect(path=None):
    path = path or DEFAULT_PATH
    if path != ":memory:":
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init(path=None):
    """Create tables and, on a fresh database, one patient with default meal times."""
    with connect(path) as conn:
        conn.executescript(SCHEMA)
        if conn.execute("SELECT COUNT(*) FROM patient").fetchone()[0] == 0:
            pid = conn.execute("INSERT INTO patient (name, now_key) VALUES ('Patient', ?)",
                               (secrets.token_urlsafe(18),)).lastrowid
            conn.executemany(
                "INSERT INTO anchor (patient_id, key, label, time) VALUES (?,?,?,?)",
                [(pid, k, label, t) for k, label, t in DEFAULT_ANCHORS])


def now_iso(dt):
    """Times are stored as local (patient time zone) ISO strings to the second."""
    return dt.replace(microsecond=0, tzinfo=None).isoformat()


def log_event(conn, kind, detail="", medication_id=None, dose_id=None, group_id=None):
    """`at` is local time like every other timestamp (the container runs with TZ set)."""
    conn.execute(
        "INSERT INTO event (at, kind, detail, medication_id, dose_id, group_id) VALUES (?,?,?,?,?,?)",
        (now_iso(datetime.now()), kind, detail, medication_id, dose_id, group_id))
