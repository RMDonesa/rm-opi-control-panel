"""Sign-in gate for movies.rmdonesa.com, using the dashboard's Google login.

movies.rmdonesa.com is a static site on the NAS behind NPM proxy host 10. NPM asks
this app on every request (nginx auth_request, see docs/npm/movies-host10-advanced.conf):

1. GET /api/movies_auth   204 if the `movies_pass` cookie is valid, 401 otherwise.
2. On 401, NPM sends the browser to https://opi.rmdonesa.com/movies/go?next=<path>.
   The dashboard cookie (opi_session) is host-only, so only this host can see it.
   Signed in and whitelisted: a 2-minute signed ticket goes back to the movies host.
   Not signed in: a "not allowed" page with a sign-in button.
3. GET movies.rmdonesa.com/_gate/enter?t=<ticket>  (NPM proxies /_gate/ to
   /api/movies_gate/enter) checks the ticket and sets `movies_pass` for 30 days.

The pass carries the dashboard login's sid and email. Every check needs that sid to
still be active (logout revokes it) and the email to still be whitelisted, and each
check also keeps the dashboard login alive (AuthSessions.is_active slides last_seen).
"""
from urllib.parse import urlencode

from flask import make_response, redirect, render_template, request, session
from itsdangerous import BadSignature, URLSafeTimedSerializer

MOVIES_ORIGIN = "https://movies.rmdonesa.com"
COOKIE = "movies_pass"
TICKET_MAX_AGE = 120
PASS_MAX_AGE = 30 * 24 * 3600

ROUTES = ("/movies/go", "/api/movies_auth", "/api/movies_gate/enter")


def safe_next(value):
    """Only a path on the movies site: '/x', never '//host' or '/\\host'."""
    if not value or not value.startswith("/") or value.startswith(("//", "/\\")):
        return "/"
    if any(c in value for c in "\r\n\t"):
        return "/"
    return value


def setup(app, auth_sessions, whitelist):
    """Register the three routes. `whitelist` is the {email: role} dict from .env."""
    def signer(salt):
        return URLSafeTimedSerializer(app.config["SECRET_KEY"], salt=salt)

    def valid(data):
        return (isinstance(data, dict)
                and data.get("email") in whitelist
                and auth_sessions.is_active(data.get("sid")))

    def no_store(resp):
        resp.headers["Cache-Control"] = "no-store"
        return resp

    @app.route("/movies/go", methods=["GET"])
    def movies_go():
        nxt = safe_next(request.args.get("next"))
        email = session.get("user_email")
        if session.get("user_role") in ("admin", "member") and email in whitelist:
            ticket = signer("movies-ticket").dumps({"sid": session.get("sid"), "email": email})
            query = urlencode({"t": ticket, "next": nxt})
            return no_store(redirect(f"{MOVIES_ORIGIN}/_gate/enter?{query}", code=302))
        return no_store(make_response(render_template("movies_denied.html"), 403))

    @app.route("/api/movies_gate/enter", methods=["GET"])
    def movies_enter():
        nxt = safe_next(request.args.get("next"))
        try:
            data = signer("movies-ticket").loads(request.args.get("t", ""), max_age=TICKET_MAX_AGE)
        except BadSignature:
            data = None
        if not valid(data):
            # Expired or forged ticket: start over at the dashboard.
            return no_store(redirect(f"https://opi.rmdonesa.com/movies/go?{urlencode({'next': nxt})}"))
        resp = redirect(nxt, code=302)
        resp.set_cookie(COOKIE, signer("movies-pass").dumps(data), max_age=PASS_MAX_AGE,
                        path="/", secure=True, httponly=True, samesite="Lax")
        return no_store(resp)

    @app.route("/api/movies_auth", methods=["GET", "HEAD"])
    def movies_auth():
        try:
            data = signer("movies-pass").loads(request.cookies.get(COOKIE, ""), max_age=PASS_MAX_AGE)
        except BadSignature:
            data = None
        return no_store(make_response("", 204 if valid(data) else 401))
