"""Medication reminder web app: admin pages here, patient pages in now.py.

Run: gunicorn -w 1 -b 0.0.0.0:$MED_PORT "med_reminder.app:create_app()"
Secrets come from the environment (.env): MED_ADMIN_PASSWORD, MED_SECRET_KEY, MED_NTFY_TOKEN.
"""
import hmac
import os
import secrets
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from flask import (Flask, abort, flash, redirect, render_template, request, session,
                   url_for)

from . import db, meds, notify, worker
from .now import bp as now_bp
from .schedule import MEAL_RULES, PRESETS, default_cutoff_min, expand_day, group_slots


def create_app(db_path=None, password=None, notifier=None):
    app = Flask(__name__)
    app.secret_key = os.environ.get("MED_SECRET_KEY") or secrets.token_hex(32)
    app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax",
                      PERMANENT_SESSION_LIFETIME=timedelta(days=30))
    path = db_path or db.DEFAULT_PATH
    admin_pw = password if password is not None else os.environ.get("MED_ADMIN_PASSWORD", "")
    if admin_pw == "changeme":
        admin_pw = ""  # the .env.example placeholder never works as a password
    db.init(path)
    notifier = notifier or notify.Ntfy()
    app.config["MED_DB"] = path
    app.extensions["med_notifier"] = notifier
    app.register_blueprint(now_bp)
    if os.environ.get("MED_WORKER") == "1":
        worker.start(path, notifier)

    def conn():
        return db.connect(path)

    def patient(c):
        return c.execute("SELECT * FROM patient ORDER BY id LIMIT 1").fetchone()

    def anchors_of(c, pid):
        return c.execute("SELECT * FROM anchor WHERE patient_id=? ORDER BY time", (pid,)).fetchall()

    @app.before_request
    def guard():
        if request.method == "POST" and request.endpoint != "now.api_act":
            sent = request.form.get("csrf", "")
            if not hmac.compare_digest(sent, session.get("csrf", "-")):
                abort(400, "Form expired. Go back, reload and try again.")
        public = ("login", "healthz", "static")
        if request.endpoint not in public and not (request.endpoint or "").startswith("now.") \
                and not session.get("admin"):
            return redirect(url_for("login"))

    @app.context_processor
    def common():
        session.setdefault("csrf", secrets.token_urlsafe(24))
        return {"csrf": session["csrf"], "PRESETS": PRESETS, "MEAL_RULES": MEAL_RULES,
                "FORMS": meds.FORMS, "UNITS": meds.UNITS, "ROUTES": meds.ROUTES,
                "DAY_NAMES": meds.DAY_NAMES, "name_of": meds.display_name}

    @app.template_filter("qty")
    def qty(value):
        return "" if value is None else f"{float(value):g}"

    @app.template_filter("dur")
    def dur(minutes):
        h, m = divmod(int(minutes), 60)
        return " ".join(x for x in (f"{h} h" if h else "", f"{m} min" if m else "") if x) or "0 min"

    @app.route("/healthz")
    def healthz():
        return {"ok": True}

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            if admin_pw and hmac.compare_digest(request.form.get("password", ""), admin_pw):
                session.clear()
                session.permanent = True
                session["admin"] = True
                return redirect(url_for("admin"))
            flash("Wrong password." if admin_pw else "MED_ADMIN_PASSWORD is not set in .env.")
        return render_template("login.html")

    @app.route("/logout", methods=["POST"])
    def logout():
        session.clear()
        return redirect(url_for("login"))

    @app.route("/")
    @app.route("/admin")
    def admin():
        with conn() as c:
            p = patient(c)
            anchors = anchors_of(c, p["id"])
            med_rows, sch = meds.load_all(c, p["id"])
        tz = ZoneInfo(p["tz"])
        today = datetime.now(tz).date()
        amap = {a["key"]: a["time"] for a in anchors}
        groups = group_slots(expand_day(med_rows, sch, amap, today))
        by_id = {m["id"]: m for m in med_rows}
        labels = {a["key"]: a["label"] for a in anchors}
        return render_template("admin.html", patient=p, meds=med_rows, schedules=sch,
                               groups=groups, by_id=by_id, labels=labels, today=today,
                               cutoff=default_cutoff_min)

    def _form_page(values, errors, med_id=None):
        with conn() as c:
            anchors = anchors_of(c, patient(c)["id"])
        return render_template("med_form.html", v=values, errors=errors, med_id=med_id,
                               anchors=anchors)

    @app.route("/admin/meds/new")
    def med_new():
        today = datetime.now(ZoneInfo("Asia/Manila")).date().isoformat()
        return _form_page({"start_date": today, "dose_qty": 1, "frequency": "QD",
                           "meal_rule": "none", "anchors": [], "days": list(range(7)),
                           "first_time": "06:00"}, {})

    @app.route("/admin/meds/<int:med_id>/edit")
    def med_edit(med_id):
        with conn() as c:
            row = c.execute("SELECT * FROM medication WHERE id=?", (med_id,)).fetchone()
            if not row:
                abort(404)
            rows = c.execute("SELECT * FROM schedule WHERE medication_id=?", (med_id,)).fetchall()
        return _form_page(meds.form_values(row, rows), {}, med_id)

    def _parse():
        with conn() as c:
            p = patient(c)
            keys = {a["key"] for a in anchors_of(c, p["id"])}
        return (p,) + meds.parse_form(request.form, keys)

    def _values_from_form():
        v = {k: request.form.get(k, "") for k in request.form}
        v["anchors"] = request.form.getlist("anchors")
        v["days"] = [int(d) for d in request.form.getlist("days") if d.isdigit()]
        return v

    @app.route("/admin/meds/review", methods=["POST"])
    def med_review():
        med_id = request.form.get("med_id", type=int)
        if request.form.get("_back"):
            return _form_page(_values_from_form(), {}, med_id)
        p, med, schedules, errors = _parse()
        if errors:
            return _form_page(_values_from_form(), errors, med_id), 422
        with conn() as c:
            labels = {a["key"]: f'{a["label"]} {a["time"]}' for a in anchors_of(c, p["id"])}
        hidden = [(k, v) for k, v in request.form.items(multi=True) if k != "csrf"]
        return render_template("med_review.html", med=med, schedules=schedules, hidden=hidden,
                               med_id=med_id, labels=labels,
                               cutoff=med["missed_cutoff_min"] or default_cutoff_min(schedules))

    @app.route("/admin/meds/confirm", methods=["POST"])
    def med_confirm():
        med_id = request.form.get("med_id", type=int)
        p, med, schedules, errors = _parse()
        if errors:
            return _form_page(_values_from_form(), errors, med_id), 422
        with conn() as c:
            meds.save(c, p["id"], med, schedules, med_id)
        worker.replan(path)
        flash(f"Saved {meds.display_name(med)}.")
        return redirect(url_for("admin"))

    @app.route("/admin/meds/<int:med_id>/<any(stop, resume):action>", methods=["POST"])
    def med_toggle(med_id, action):
        with conn() as c:
            meds.set_active(c, med_id, action == "resume")
        worker.replan(path)
        return redirect(url_for("admin"))

    @app.route("/admin/settings", methods=["GET", "POST"])
    def settings():
        with conn() as c:
            p = patient(c)
            anchors = anchors_of(c, p["id"])
            if request.method == "POST":
                from .schedule import parse_hhmm
                try:
                    for a in anchors:
                        t = request.form.get(f"anchor_{a['key']}", a["time"]).strip()
                        hh, mm = parse_hhmm(t)
                        c.execute("UPDATE anchor SET time=? WHERE id=?", (f"{hh:02d}:{mm:02d}", a["id"]))
                except ValueError:
                    flash("Times must look like 07:30.")
                    return redirect(url_for("settings"))
                name = request.form.get("name", "").strip() or p["name"]
                topic = request.form.get("ntfy_topic", "").strip() or None
                c.execute("UPDATE patient SET name=?, ntfy_topic=?, caregiver_topic=? WHERE id=?",
                          (name, topic, request.form.get("caregiver_topic", "").strip() or None,
                           p["id"]))
                db.log_event(c, "settings_saved")
                flash("Saved. Every medicine tied to a meal follows the new times.")
                replan = True
            else:
                replan = False
                link = worker.now_link(c) or url_for("now.page", k=p["now_key"], _external=True)
        if replan:
            worker.replan(path)
            return redirect(url_for("admin"))
        return render_template("settings.html", patient=p, anchors=anchors, now_link=link)

    @app.route("/admin/test-ntfy", methods=["POST"])
    def test_ntfy():
        with conn() as c:
            p = patient(c)
            link = worker.now_link(c)
        if not p["ntfy_topic"]:
            flash("Set the patient's ntfy topic first.")
        else:
            msg = {"topic": p["ntfy_topic"], "title": "💊 Test from Medicines",
                   "message": "If every phone shows this, reminders will reach him.", "tags": ["pill"]}
            if link:
                msg["click"] = link
            ok = notifier.publish(msg)
            flash("Test sent." if ok else "Sending failed: check MED_NTFY_URL and MED_NTFY_TOKEN.")
        return redirect(url_for("settings"))

    return app
