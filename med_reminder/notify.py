"""ntfy client and button tokens for the medication reminder.

Every reminder of one dose group uses the same ntfy `sequence_id`, so a repeat replaces
the old notification and a DELETE removes it from every phone (ntfy ≥ 2.16).
Env: MED_NTFY_URL (default NTFY_URL), MED_NTFY_TOKEN, MED_PUBLIC_URL.
"""
import json
import logging
import os
import secrets
import urllib.error
import urllib.parse
import urllib.request
from datetime import timedelta

log = logging.getLogger("med_reminder.notify")
TOKEN_TTL = timedelta(hours=24)


class Ntfy:
    def __init__(self, url=None, token=None, public_url=None):
        self.url = (url or os.environ.get("MED_NTFY_URL") or os.environ.get("NTFY_URL", "")).rstrip("/")
        self.token = token if token is not None else os.environ.get("MED_NTFY_TOKEN", "")
        self.public_url = (public_url or os.environ.get("MED_PUBLIC_URL", "")).rstrip("/")

    def _request(self, method, url, body=None):
        if not self.url:
            log.warning("ntfy URL not set; skipping %s", method)
            return False
        req = urllib.request.Request(url, data=body, method=method)
        req.add_header("Content-Type", "application/json")
        if self.token:
            req.add_header("Authorization", f"Bearer {self.token}")
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                return 200 <= resp.status < 300
        except (urllib.error.URLError, OSError) as exc:
            log.warning("ntfy %s failed: %s", method, exc)
            return False

    def publish(self, message):
        return self._request("POST", self.url + "/", json.dumps(message).encode())

    def delete(self, topic, seq_id):
        path = f"/{urllib.parse.quote(topic)}/{urllib.parse.quote(seq_id)}"
        return self._request("DELETE", self.url + path)


def new_token(conn, group_id, action, now):
    tok = secrets.token_urlsafe(16)
    conn.execute("INSERT INTO token (id, group_id, action, expires_at) VALUES (?,?,?,?)",
                 (tok, group_id, action, (now + TOKEN_TTL).replace(microsecond=0).isoformat()))
    return tok


def use_token(conn, tok, now):
    """Return (group_id, action) for a valid unused token and mark it used, else None."""
    row = conn.execute("SELECT * FROM token WHERE id=?", (tok,)).fetchone()
    if not row or row["used_at"] or row["expires_at"] < now.isoformat():
        return None
    conn.execute("UPDATE token SET used_at=? WHERE id=?", (now.replace(microsecond=0).isoformat(), tok))
    return row["group_id"], row["action"]


def dose_line(med):
    """'Sugar pill (Metformin 500 mg) × 1 tablet' — nickname first, it is what he knows."""
    name = " ".join(x for x in (med["generic_name"], med["strength"]) if x)
    shown = f"{med['nickname']} ({name})" if med["nickname"] else name
    return f"{shown} × {float(med['dose_qty']):g} {med['dose_unit']}"


def build_message(notifier, topic, now_link, group, meds, kind, tokens, repeat=0):
    """kind: 'ask_meal' | 'take' | 'eat_now'. tokens: {action: token}."""
    lines = [dose_line(m) for m in meds]
    label = group["label"]
    if kind == "ask_meal":
        title = f"🍽️ {label}: have you eaten?"
        body = "Medicines after this meal:\n" + "\n".join(lines)
        buttons = [("ate", "I ate ✓"), ("snooze", "Snooze 15m")]
    elif kind == "take":
        title = f"💊 Take now: {label} ({len(meds)})"
        body = "\n".join(lines)
        if group["meal_rule"] == "before":
            body += "\nTake before eating."
        buttons = [("took", "Took all ✓"), ("snooze", "Snooze 10m")]
    else:
        title = f"🍽️ You can eat now ({label})"
        body = "Your before-meal medicine has had time to work."
        buttons = []
    if repeat:
        title = f"({repeat + 1}) {title}"
    msg = {"topic": topic, "sequence_id": group["seq_id"], "title": title, "message": body,
           "priority": 4 if repeat else 3, "tags": ["pill"]}
    if now_link:
        msg["click"] = now_link
    actions = [{"action": "http", "label": text, "method": "POST", "clear": True,
                "url": f"{notifier.public_url}/api/act/{tokens[act]}"}
               for act, text in buttons if act in tokens and notifier.public_url]
    if now_link and buttons:
        actions.append({"action": "view", "label": "Open", "url": now_link, "clear": False})
    if actions:
        msg["actions"] = actions[:3]
    return msg
