"""Find finished timelapse videos on the 3D printers (used by printer_videos.py).

Snapmaker U1 (Klipper/Moonraker): files in the `timelapse` root, e.g.
  "G-Clamp deeper_PETG_2h14m_20261218033337.mp4" (+ ".jpg" and "_cover.jpg" thumbnails).
  Listed with GET /server/files/list?root=timelapse, downloaded from
  /server/files/timelapse/<path>, deleted with DELETE on the same URL.

Elegoo CC2 (MQTT, stock firmware): print history is method 1036. Each entry has
  time_lapse_video_status (0 none, 1 frames only, 2 MP4 ready, 3 render failed) and a relative
  time_lapse_video_url. A ready MP4 downloads from
  http://<ip>/download?X-Token=<access code>&file_name=<url>. No known way to delete it, and the
  printer keeps only the last 50 prints, so it must be copied soon after each print.

Every item is a dict: id, name (safe file name without extension), url, size, thumb_url,
delete_urls (Snapmaker only).
"""

import json
import re
import time
import urllib.parse
import urllib.request

SAFE_RE = re.compile(r"[^A-Za-z0-9._+()-]+")
SM_STAMP_RE = re.compile(r"^(?P<title>.+)_(?P<ts>\d{14})$")
NAME_MAX = 100
ELEGOO_HISTORY_METHOD = 1036
ELEGOO_VIDEO_READY = 2


def safe_part(text: str) -> str:
    """File-name-safe version of text: spaces etc. become '-', no leading dot."""
    s = SAFE_RE.sub("-", str(text or "")).strip("-.")
    s = re.sub(r"-{2,}", "-", s)
    return s[:NAME_MAX].rstrip("-.") or "print"


def snapmaker_name(path: str) -> str:
    """"G-Clamp deeper_PETG_2h14m_20261218033337.mp4" -> "20261218-033337_G-Clamp-deeper_PETG_2h14m"."""
    base = path.rsplit("/", 1)[-1].rsplit(".", 1)[0]
    m = SM_STAMP_RE.match(base)
    if not m:
        return safe_part(base)
    ts = m.group("ts")
    return f"{ts[:8]}-{ts[8:]}_{safe_part(m.group('title'))}"


def elegoo_name(entry: dict, tz_offset_sec: int = None) -> str:
    """Start time (local) + G-code name without ".gcode"."""
    begin = int(entry.get("begin_time") or 0)
    stamp = time.strftime("%Y%m%d-%H%M%S", time.localtime(begin)) if tz_offset_sec is None \
        else time.strftime("%Y%m%d-%H%M%S", time.gmtime(begin + tz_offset_sec))
    task = re.sub(r"\.gcode$", "", str(entry.get("task_name") or "print"), flags=re.I)
    return f"{stamp}_{safe_part(task)}"


def _http_json(url: str, timeout: float = 8.0):
    req = urllib.request.Request(url, headers={"User-Agent": "OPiDashboard/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def snapmaker_items(ip: str, port: int = 7125, get_json=_http_json) -> list:
    """Finished timelapse MP4s on the Snapmaker, oldest first."""
    base = f"http://{ip}:{port}/server/files/timelapse/"
    files = get_json(f"http://{ip}:{port}/server/files/list?root=timelapse").get("result") or []
    paths = {f.get("path") for f in files}
    items = []
    for f in sorted(files, key=lambda f: f.get("modified") or 0):
        path = str(f.get("path") or "")
        if not path.lower().endswith(".mp4") or path.startswith("."):
            continue
        stem = path[:-4]
        thumbs = [p for p in (f"{stem}_cover.jpg", f"{stem}.jpg") if p in paths]
        url = lambda p: base + urllib.parse.quote(p, safe="/")
        items.append({
            "id": path, "name": snapmaker_name(path), "url": url(path),
            "size": int(f.get("size") or 0),
            "thumb_url": url(thumbs[0]) if thumbs else "",
            "delete_urls": [url(path)] + [url(p) for p in thumbs],
        })
    return items


def elegoo_items(history: list, ip: str, access_code: str) -> list:
    """Ready MP4s from an Elegoo history list, oldest first."""
    items = []
    for e in sorted(history or [], key=lambda e: e.get("begin_time") or 0):
        rel = str(e.get("time_lapse_video_url") or "")
        if e.get("time_lapse_video_status") != ELEGOO_VIDEO_READY or not rel.endswith(".mp4"):
            continue
        q = urllib.parse.urlencode({"X-Token": access_code, "file_name": rel})
        items.append({
            "id": str(e.get("task_id") or rel), "name": elegoo_name(e),
            "url": f"http://{ip}/download?{q}", "size": int(e.get("time_lapse_video_size") or 0),
            "thumb_url": "", "delete_urls": [],
        })
    return items


def elegoo_history(ip: str, sn: str, access_code: str, client_id: str = "1_PC_1620",
                   timeout: float = 15.0) -> list:
    """Ask the Elegoo for its print history over MQTT (own short-lived client, so the
    dashboard's status connection is never kicked). Raises on no answer."""
    import paho.mqtt.client as mqtt  # imported here: only the Pi container has it

    got = {}
    req_topic = f"elegoo/{sn}/{client_id}/api_request"

    def ask(c):
        c.publish(req_topic, json.dumps({"id": int(time.time()), "method": ELEGOO_HISTORY_METHOD,
                                         "params": {}}))

    def on_connect(c, *_a, **_k):
        c.subscribe(f"elegoo/{sn}/{client_id}/api_response")
        c.subscribe(f"elegoo/{sn}/{client_id}_req/register_response")
        c.publish(f"elegoo/{sn}/api_register",
                  json.dumps({"client_id": client_id, "request_id": f"{client_id}_req"}))

    def on_message(c, _u, msg):
        try:
            p = json.loads(msg.payload)
        except ValueError:
            return
        if msg.topic.endswith("register_response"):
            ask(c)  # "already registered" is fine too
        elif p.get("method") == ELEGOO_HISTORY_METHOD:
            got["list"] = (p.get("result") or {}).get("history_task_list") or []

    try:
        c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=client_id)
    except AttributeError:  # paho-mqtt 1.x
        c = mqtt.Client(client_id=client_id)
    c.username_pw_set("elegoo", access_code)
    c.on_connect, c.on_message = on_connect, on_message
    c.connect(ip, 1883, keepalive=15)
    c.loop_start()
    try:
        end = time.time() + timeout
        asked_direct = False
        while "list" not in got and time.time() < end:
            time.sleep(0.25)
            if not asked_direct and time.time() > end - timeout + 3:
                ask(c)  # no register reply after 3 s: ask anyway
                asked_direct = True
    finally:
        c.loop_stop()
        c.disconnect()
    if "list" not in got:
        raise TimeoutError("no history reply from Elegoo")
    return got["list"]
