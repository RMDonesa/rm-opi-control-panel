"""Background loop that runs the reminder engine every TICK_S seconds.

Started once by create_app when MED_WORKER=1 (the container sets it; gunicorn runs a
single worker, so there is exactly one loop). Errors are logged and the loop goes on.
"""
import logging
import os
import threading
import time
from zoneinfo import ZoneInfo

from . import db, engine

log = logging.getLogger("med_reminder.worker")
TICK_S = 30


def now_link(conn):
    base = os.environ.get("MED_PUBLIC_URL", "").rstrip("/")
    key = conn.execute("SELECT now_key FROM patient ORDER BY id LIMIT 1").fetchone()[0]
    return f"{base}/now?k={key}" if base and key else ""


def _now(conn):
    tz = conn.execute("SELECT tz FROM patient ORDER BY id LIMIT 1").fetchone()[0]
    return engine.local_now(ZoneInfo(tz))


def run_once(path, notifier):
    with db.connect(path) as conn:
        engine.tick(conn, notifier, _now(conn), now_link(conn))


def replan(path):
    """After a medicine or meal-time edit: rebuild today's groups that have not started."""
    with db.connect(path) as conn:
        now = _now(conn)
        p = conn.execute("SELECT * FROM patient ORDER BY id LIMIT 1").fetchone()
        engine.plan_day(conn, p, now.date(), now)


def start(path, notifier):
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")

    def loop():
        log.info("reminder worker started")
        while True:
            try:
                run_once(path, notifier)
            except Exception:  # keep reminding even after a bad tick
                log.exception("tick failed")
            time.sleep(TICK_S)
    t = threading.Thread(target=loop, name="med-worker", daemon=True)
    t.start()
    return t
