"""Small checks that keep secrets out of replies and unsafe text out of router commands."""
import os
import re

DEVICE_KEY_FIELDS = ("key", "local_key", "localKey")
_VOUCHER_BAD = re.compile(r'["\\$\x00-\x1f\x7f]')  # can end or expand a quoted RouterOS string


def without_keys(devices):
    """Copy of a device list without the Tuya local keys."""
    return [{k: v for k, v in d.items() if k not in DEVICE_KEY_FIELDS} if isinstance(d, dict) else d
            for d in devices or []]


def with_saved_keys(devices, saved):
    """Puts back the keys the browser never received, matched by device id."""
    known = {}
    for d in saved or []:
        if isinstance(d, dict):
            known[d.get("id")] = {k: d[k] for k in DEVICE_KEY_FIELDS if k in d}
    return [{**known.get(d.get("id"), {}), **d} if isinstance(d, dict) else d for d in devices or []]


def settings_without_keys(settings):
    out = dict(settings or {})
    if isinstance(out.get("member_tuya_devices"), list):
        out["member_tuya_devices"] = without_keys(out["member_tuya_devices"])
    return out


def member_may_switch(settings, device_id, dps):
    """True if every switch in dps is one the admin assigned to members, set to on or off."""
    allowed = {(str(d.get("id")), str(d.get("dp")))
               for d in (settings or {}).get("member_tuya_devices") or [] if isinstance(d, dict)}
    return bool(dps) and all((str(device_id), str(dp)) in allowed and isinstance(value, bool)
                             for dp, value in dps.items())


def network_for_browser(config):
    out = {k: v for k, v in config.items() if k != "password"}
    out["has_password"] = bool(config.get("password"))
    return out


def network_to_save(new, old):
    """A blank password means "keep the saved one"."""
    out = {k: str(new.get(k, old.get(k, "")) or "") for k in ("ssid", "server_ip", "mac")}
    out["password"] = str(new.get("password") or old.get("password") or "")
    return out


def voucher_text(value, limit=64):
    """The value as text, or ValueError if it could break out of the router command."""
    text = "" if value is None else str(value).strip()
    if len(text) > limit or _VOUCHER_BAD.search(text):
        raise ValueError("Voucher text has characters that are not allowed or is too long")
    return text


def file_inside(folder, name):
    """Full path of a plain file name inside folder, or None."""
    if not isinstance(name, str) or not name or name != os.path.basename(name) or name in (".", ".."):
        return None
    path = os.path.realpath(os.path.join(folder, name))
    if os.path.dirname(path) != os.path.realpath(folder) or not os.path.isfile(path):
        return None
    return path
