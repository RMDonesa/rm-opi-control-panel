"""Router numbers for the MikroTik tab. Read-only: only print commands and one traffic sample.

One API connection reads everything. A part the router does not have (no sensor, no hotspot)
becomes None, never 0, so the page can tell "none" from "not known".
"""

PORT_TYPES = ("ether", "wifi", "wlan", "lte")
TEMP_NAMES = ("cpu-temperature", "temperature", "board-temperature1")


def _read(api, cmd, **params):
    """All rows of a reply (librouteros sends a command only once its reply is read)."""
    return list(api(cmd, **params))


def _optional(fn, *args):
    """None when the router refuses a command. A lost connection still stops the whole read."""
    try:
        return fn(*args)
    except OSError:
        raise
    except Exception:
        return None


def _int(value):
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return None


def _usage(free, total):
    free, total = _int(free), _int(total)
    if free is None or not total:
        return None
    return {"free": free, "total": total, "percent": round((total - free) * 100 / total)}


def _temperature(api):
    rows = _read(api, "/system/health/print")
    values = {r["name"]: r.get("value") for r in rows if "name" in r}  # RouterOS 7
    if not values and rows:
        values = rows[0]                                               # RouterOS 6
    return next((_int(values[n]) for n in TEMP_NAMES if _int(values.get(n)) is not None), None)


def _count(api, cmd, field, only=None):
    rows = _read(api, cmd, **{".proplist": field})
    return len(rows) if only is None else sum(r.get(field) == only for r in rows)


def _traffic(api, names):
    rows = _read(api, "/interface/monitor-traffic", interface=",".join(names), once="")
    return {r.get("name"): r for r in rows}


def _ports(api):
    rows = _read(api, "/interface/print", **{".proplist": "name,type,running,disabled,comment"})
    rows = [r for r in rows if r.get("type") in PORT_TYPES and not r.get("disabled")]
    up = [str(r["name"]) for r in rows if r.get("running")]
    traffic = (_optional(_traffic, api, up) or {}) if up else {}
    ports = []
    for r in rows:
        now = traffic.get(r["name"], {})
        ports.append({"name": str(r["name"]), "comment": str(r.get("comment") or ""), "up": bool(r.get("running")),
                      "rx": _int(now.get("rx-bits-per-second")), "tx": _int(now.get("tx-bits-per-second"))})
    return ports


def brief(api) -> dict:
    """The two numbers of the Redtop card on Home."""
    res = _read(api, "/system/resource/print")[0]
    return {"uptime": str(res.get("uptime") or ""),
            "users": _optional(_count, api, "/ip/hotspot/active/print", ".id")}


def overview(api) -> dict:
    res = _read(api, "/system/resource/print")[0]
    return {
        "uptime": str(res.get("uptime") or ""),
        "cpu_load": _int(res.get("cpu-load")),
        "memory": _usage(res.get("free-memory"), res.get("total-memory")),
        "storage": _usage(res.get("free-hdd-space"), res.get("total-hdd-space")),
        "version": str(res.get("version") or ""),
        "model": str(res.get("board-name") or ""),
        "users": _optional(_count, api, "/user/active/print", "name"),
        "temperature": _optional(_temperature, api),
        "hotspot_active": _optional(_count, api, "/ip/hotspot/active/print", ".id"),
        "dhcp_bound": _optional(_count, api, "/ip/dhcp-server/lease/print", "status", "bound"),
        "ports": _optional(_ports, api),
    }
