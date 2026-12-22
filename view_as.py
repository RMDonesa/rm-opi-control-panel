"""Admin "View as member": see and test the dashboard exactly as a member does.

POST /api/view_as {"member": true} turns this browser's login into a member login, so the
server refuses admin routes too (not just hidden buttons). {"member": false} turns it back,
only for a login that started as admin and whose email is still an admin in .env. Other
devices and other people are not affected. Logging out and in again also restores admin.
"""
from flask import Blueprint, jsonify, request, session

bp = Blueprint("view_as", __name__)
FLAG = "view_as_member"  # in the signed session cookie: this member login is really an admin
_state = {"whitelist": {}}


@bp.route("/api/view_as", methods=["GET", "POST"])
def api_view_as():
    if session.get("user_role") not in ("admin", "member"):
        return jsonify({"status": "error", "message": "Sign in required"}), 401
    if request.method == "POST":
        payload = request.get_json(silent=True)
        want = payload.get("member") if isinstance(payload, dict) else None
        if not isinstance(want, bool):
            return jsonify({"status": "error", "message": "Invalid request"}), 400
        if want and session["user_role"] == "admin":
            session["user_role"] = "member"
            session[FLAG] = True
        elif not want and session["user_role"] == "member":
            if not session.get(FLAG) or _state["whitelist"].get(session.get("user_email")) != "admin":
                return jsonify({"status": "error", "message": "Admin authorization required"}), 403
            session["user_role"] = "admin"
            session.pop(FLAG)
    return jsonify({"status": "success", "role": session["user_role"], "viewing": bool(session.get(FLAG))})


def setup(app, whitelist):
    """whitelist: the {email: role} dict from .env."""
    _state["whitelist"] = whitelist
    app.register_blueprint(bp)
