"""Sign-in gate for redtop.rmdonesa.com (Redtop Billing), using the dashboard's Google login.

Same handoff as movies_gate.py: nginx asks /api/billing_auth on every request (config:
docs/npm/redtop-advanced.conf). No pass: the browser goes to /billing/go here, which hands a
2-minute signed ticket back to redtop.rmdonesa.com/_gate/enter, and that sets `billing_pass`.

Different from movies:
- Each device gets its own entry in data/billing_devices.json, valid 365 days after its last
  use. Signing out of the dashboard does not touch it; an admin can remove one device.
- Only emails in BILLING_USERS (.env, comma list) that are also dashboard users get in.
  Empty means nobody.
"""
import hashlib
from datetime import datetime, timedelta, timezone
from urllib.parse import unquote, urlencode

from flask import make_response, redirect, render_template, request, session
from itsdangerous import BadSignature, URLSafeTimedSerializer

from movies_gate import safe_next

BILLING_ORIGIN = "https://redtop.rmdonesa.com"
GO_URL = "https://opi.rmdonesa.com/billing/go"
COOKIE = "billing_pass"
TICKET_MAX_AGE = 120
PASS_MAX_AGE = 365 * 24 * 3600
MANILA = timezone(timedelta(hours=8))


def parse_users(raw):
    """'a@x.com, B@x.com' -> {'a@x.com', 'b@x.com'}"""
    return {e.strip().lower() for e in raw.split(",") if e.strip()}


def device_id(sid):
    """Safe to show on a page; the sid itself is the secret."""
    return hashlib.sha256(sid.encode()).hexdigest()[:12]


def device_label(agent):
    names = (("iPhone", "iPhone"), ("iPad", "iPad"), ("Android", "Android"),
             ("Macintosh", "Mac"), ("Windows", "Windows PC"), ("Linux", "Linux PC"))
    return next((label for word, label in names if word in agent), "")


def raw_next():
    """Everything after `next=`. nginx sends the path unescaped, so its own & must survive."""
    query = request.query_string.decode("latin-1")
    value = ("&" + query).partition("&next=")[2]
    if value[:3].lower() == "%2f":
        value = unquote(value)
    return safe_next(value)


def setup(app, auth_sessions, devices, whitelist, billing_users):
    """`auth_sessions`: dashboard logins. `devices`: AuthSessions store of billing devices."""
    def signer(salt):
        return URLSafeTimedSerializer(app.config["SECRET_KEY"], salt=salt)

    def read(salt, value, max_age):
        try:
            data = signer(salt).loads(value, max_age=max_age)
        except BadSignature:
            return {}
        return data if isinstance(data, dict) else {}

    def allowed(email):
        return email in whitelist and email in billing_users

    def no_store(resp):
        resp.headers["Cache-Control"] = "no-store"
        return resp

    def give_pass(resp, sid):
        resp.set_cookie(COOKIE, signer("billing-pass").dumps({"sid": sid}), max_age=PASS_MAX_AGE,
                        path="/", secure=True, httponly=True, samesite="Lax")
        return no_store(resp)

    @app.route("/billing/go", methods=["GET"])
    def billing_go():
        nxt = raw_next()
        email = session.get("user_email")
        signed_in = session.get("user_role") in ("admin", "member")
        if signed_in and allowed(email):
            ticket = signer("billing-ticket").dumps({"sid": session.get("sid"), "email": email})
            query = urlencode({"t": ticket, "next": nxt})
            return no_store(redirect(f"{BILLING_ORIGIN}/_gate/enter?{query}", code=302))
        page = render_template("billing_signin.html", signed_in=signed_in, next=nxt)
        return no_store(make_response(page, 403 if signed_in else 401))

    @app.route("/api/billing_gate/enter", methods=["GET"])
    def billing_enter():
        nxt = safe_next(request.args.get("next"))
        data = read("billing-ticket", request.args.get("t", ""), TICKET_MAX_AGE)
        if not (allowed(data.get("email")) and auth_sessions.is_active(data.get("sid"))):
            # Expired or forged ticket: start over at the dashboard.
            return no_store(redirect(f"{GO_URL}?{urlencode({'next': nxt})}", code=302))
        return give_pass(redirect(nxt, code=302), devices.create(data["email"], device_label(request.user_agent.string)))

    @app.route("/api/billing_auth", methods=["GET", "HEAD"])
    def billing_auth():
        sid = read("billing-pass", request.cookies.get(COOKIE, ""), PASS_MAX_AGE).get("sid")
        email = next((e["email"] for e in devices.entries() if e["sid"] == sid), None)
        if not (sid and allowed(email) and devices.is_active(sid)):
            return no_store(make_response("", 401))
        return give_pass(make_response("", 204), sid)  # renews the cookie on every visit

    @app.route("/billing/devices", methods=["GET"])  # admin only (access_control.py)
    def billing_devices_page():
        rows = [{"id": device_id(e["sid"]), "email": e["email"], "label": e["label"],
                 "last_used": datetime.fromtimestamp(e["last_seen"], MANILA).strftime("%b %d, %Y %I:%M %p")}
                for e in devices.entries()]
        people = {}
        for row in rows:
            people.setdefault(row["email"], []).append(row)
        return no_store(make_response(render_template("billing_devices.html", people=people)))

    @app.route("/billing/devices/remove", methods=["POST"])  # admin only
    def billing_devices_remove():
        wanted = request.form.get("id", "")
        entry = next((e for e in devices.entries() if device_id(e["sid"]) == wanted), None)
        if entry:
            # Logins first: a lost phone still signed in to the dashboard would get a new pass at once.
            for login in auth_sessions.entries():
                if login["email"] == entry["email"] and login["sid"] != session.get("sid"):
                    auth_sessions.revoke(login["sid"])
            for device in devices.entries():
                same_person = request.form.get("all") and device["email"] == entry["email"]
                if same_person or device["sid"] == entry["sid"]:
                    devices.revoke(device["sid"])
        return no_store(redirect("/billing/devices", code=303))
