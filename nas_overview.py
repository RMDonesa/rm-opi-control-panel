"""NAS tab overview: resources, main services and containers, read in one SSH call.

Reads, never writes. Disk temperatures come from Unraid's own disks.ini, so a sleeping disk
is not woken. Caching is done in app.py (/nas/overview).
"""
import re
import socket

import backup_config
from nas_backup_status import _ssh

NAS_IP = backup_config.load()["NAS_HOST"]

# Main services: (id, name, host, port, link). The tunnel has no port: its container is checked.
SERVICES = (
    ("unraid", "Unraid", NAS_IP, 880, "https://nas.rmdonesa.com"),
    ("proxy", "Proxy", NAS_IP, 80, "https://dns.rmdonesa.com"),
    ("immich", "Immich", NAS_IP, 8080, "https://photos.rmdonesa.com"),
    ("jellyfin", "Jellyfin", "10.0.100.6", 8096, "https://media.rmdonesa.com"),
    ("smb", "Files", NAS_IP, 445, f"smb://{NAS_IP}"),
    ("cameras", "Cameras", NAS_IP, 1984, "#cctv-tab"),
)
TUNNEL_CONTAINER = "Unraid-Cloudflared-Tunnel"

_SCRIPT = r'''
echo "CPU|$(head -n 1 /proc/stat)"; sleep 0.5; echo "CPU|$(head -n 1 /proc/stat)"
echo "UP|$(cut -d' ' -f1 /proc/uptime)"
awk '/^MemTotal|^MemAvailable/ {print "MEM|" $1 "|" $2}' /proc/meminfo
for d in /sys/class/hwmon/hwmon*; do
  [ "$(cat "$d/name")" = coretemp ] && echo "CPUTEMP|$(cat "$d/temp1_input")"
  for f in "$d"/fan*_input; do [ -f "$f" ] && echo "FAN|$(cat "$f")"; done
done 2>/dev/null
zpool list -Hp -o name,size,alloc,health 2>/dev/null | while read -r n s a h; do echo "POOL|$n|$s|$a|$h"; done
awk -F'"' '/^name=/ {n=$2} /^temp=/ {print "DISK|" n "|" $2}' /var/local/emhttp/disks.ini 2>/dev/null
docker ps -a --format 'CT|{{.Names}}|{{.State}}|{{.Status}}' 2>/dev/null && echo DOCKER_OK
true
'''


def _num(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _cpu_percent(samples):
    """Busy share between two /proc/stat lines; idle and iowait count as not busy."""
    if len(samples) != 2:
        return None
    a, b = ([int(x) for x in s.split()[1:9]] for s in samples)
    total = sum(b) - sum(a)
    idle = (b[3] + b[4]) - (a[3] + a[4])
    return round(100 * (total - idle) / total) if total > 0 else None


def _container(name, state, status):
    if state == "running":
        kind = "warn" if "unhealthy" in status else "on"
    else:
        kind = "warn" if state in ("restarting", "dead") else "off"
    detail = re.sub(r"\s*\((healthy|health: starting)\)", "", status)
    return {"name": name, "state": kind, "detail": detail}


def parse(out):
    """Turns the script's output into the overview. A value the NAS did not give is None."""
    cpu, mem, fans, pools, temps, containers = [], {}, [], [], {}, []
    res = {"cpu": None, "cpu_temp": None, "memory": None, "fan_rpm": None, "uptime": None}
    docker_ok = False
    for line in out.splitlines():
        kind, *p = line.split("|")
        if kind == "CPU" and p:
            cpu.append(p[0])
        elif kind == "UP" and p:
            res["uptime"] = _num(p[0])
        elif kind == "MEM" and len(p) == 2:
            mem[p[0].rstrip(":")] = _num(p[1])
        elif kind == "CPUTEMP" and _num(p[0]) is not None:
            res["cpu_temp"] = round(_num(p[0]) / 1000)
        elif kind == "FAN" and _num(p[0]) is not None:
            fans.append(int(_num(p[0])))
        elif kind == "POOL" and len(p) == 4:
            pools.append(p)
        elif kind == "DISK" and len(p) == 2 and _num(p[1]) is not None:
            temps[p[0]] = round(_num(p[1]))
        elif kind == "CT" and len(p) >= 3:
            containers.append(_container(p[0], p[1], "|".join(p[2:])))
        elif kind == "DOCKER_OK":
            docker_ok = True
    res["cpu"] = _cpu_percent(cpu)
    if mem.get("MemTotal") and mem.get("MemAvailable") is not None:
        res["memory"] = {"percent": round(100 * (1 - mem["MemAvailable"] / mem["MemTotal"])),
                         "used": int((mem["MemTotal"] - mem["MemAvailable"]) * 1024),
                         "total": int(mem["MemTotal"] * 1024)}
    if fans:
        res["fan_rpm"] = max(fans)  # the board also reports fan headers with nothing connected (0)
    res["storage"] = []
    for name, size, used, health in pools:
        size, used = _num(size), _num(used)
        # A pool's extra disks are named after it with a number: cache_drive, cache_drive2
        hot = [t for d, t in temps.items() if re.fullmatch(re.escape(name) + r"\d*", d)]
        res["storage"].append({"name": name, "used": used, "size": size, "health": health,
                               "percent": round(100 * used / size) if size and used is not None else None,
                               "temp": max(hot) if hot else None})
    order = {"warn": 0, "on": 1, "off": 2}
    containers.sort(key=lambda c: (order[c["state"]], c["name"].lower()))
    return {"resources": res, "containers": containers if docker_ok else None}


def _port_open(host, port):
    try:
        with socket.create_connection((host, port), timeout=0.5):
            return True
    except OSError:
        return False


def overview():
    """{"reachable", "resources", "containers", "services"}. Service state: on, off or unknown."""
    services = [{"id": i, "name": n, "url": url, "state": "on" if _port_open(host, port) else "off"}
                for i, n, host, port, url in SERVICES]
    out = _ssh(_SCRIPT, timeout=12)
    data = parse(out) if out is not None else {"resources": None, "containers": None}
    tunnel = "unknown"
    if data["containers"] is not None:
        states = {c["name"]: c["state"] for c in data["containers"]}
        tunnel = "on" if states.get(TUNNEL_CONTAINER) == "on" else "off"
    services.append({"id": "tunnel", "name": "Tunnel", "url": None, "state": tunnel})
    return {"reachable": out is not None, "services": services, **data}
