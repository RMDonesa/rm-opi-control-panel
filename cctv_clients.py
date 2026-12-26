"""Local LAN alarm event clients for iCSee (DVRIP 34567) and Tapo (ONVIF 2020)."""

import base64
import datetime
import hashlib
import json
import logging
import os
import re
import socket
import struct
import threading
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

import requests

import cctv_cameras

logger = logging.getLogger(__name__)

DVRIP_PORT = 34567
TAPO_ONVIF_PORT = 2020
ONVIF_MIN_GAP = 1.0  # seconds between checks: with motion in view the Tapo answers at once, ~11 times a second
GO2RTC_STREAMS_URL = os.environ.get("GO2RTC_STREAMS_URL", "http://10.0.100.5:1984/api/streams")
_HUMAN_KW = (
    "human", "pedestrian", "person", "intrusion", "linecross",
    "tripwire", "perimeter", "appevent", "ipc_alarm", "intell",
)
_go2rtc_cache = {"ts": 0.0, "creds": {}}
_go2rtc_lock = threading.Lock()


def sofia_hash(password: str) -> str:
    """Compute the 8-char Xiongmai/Sofia MD5 hash used by DVRIP login."""
    digest = hashlib.md5(password.encode("utf-8")).digest()
    chars = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
    return "".join(chars[(digest[i] + digest[i + 1]) % 62] for i in range(0, 16, 2))


def classify_dvrip_event(event_raw: str, info: dict = None) -> str:
    """Classify a DVRIP AlarmInfo payload as 'human' or 'motion'."""
    blob = f"{event_raw} {json.dumps(info or {}, separators=(',', ':'))}".lower()
    return "human" if any(k in blob for k in _HUMAN_KW) else "motion"


_ONVIF_HUMAN_ITEMS = (
    "ispeople", "isperson", "isintrusion", "isareaintrusion",
    "islinecross", "islinecrossing", "istpsmartevent", "istamper",
)
_ONVIF_HUMAN_TOPICS = ("people", "person", "human", "intrusion", "linecross", "smartevent", "tamper")


def _local_tag(tag: str) -> str:
    return tag.rsplit("}", 1)[-1] if "}" in tag else tag


def _classify_onvif_item(name: str, val: str, topic: str = ""):
    if str(val or "").strip().lower() not in ("true", "1"):
        return None
    lname = str(name or "").strip().lower()
    ltopic = str(topic or "").strip().lower()
    if lname in _ONVIF_HUMAN_ITEMS or any(k in ltopic for k in _ONVIF_HUMAN_TOPICS):
        label = name or topic.rsplit("/", 1)[-1] or "SmartEvent"
        return ("human", label)
    if lname in ("ismotion", "state") or "motion" in ltopic:
        return ("motion", name or "IsMotion")
    return None


def parse_onvif_events(xml_text: str) -> list:
    """Extract active (kind, name) pairs from an ONVIF PullMessages XML body."""
    if not xml_text:
        return []
    found_human = found_motion = None
    parsed_via_xml = False
    try:
        root = ET.fromstring(xml_text)
        parsed_via_xml = True
        msgs = [el for el in root.iter() if _local_tag(el.tag) == "NotificationMessage"]
        containers = msgs if msgs else [root]
        for msg in containers:
            topic = ""
            for el in msg.iter():
                if _local_tag(el.tag) == "Topic" and el.text:
                    topic = el.text.strip()
                    break
            data_nodes = [el for el in msg.iter() if _local_tag(el.tag) == "Data"]
            search_nodes = data_nodes if data_nodes else [msg]
            for dn in search_nodes:
                for item in dn.iter():
                    if _local_tag(item.tag) != "SimpleItem":
                        continue
                    hit = _classify_onvif_item(item.attrib.get("Name", ""), item.attrib.get("Value", ""), topic)
                    if not hit:
                        continue
                    if hit[0] == "human":
                        found_human = hit
                    elif not found_motion:
                        found_motion = hit
    except ET.ParseError:
        pass

    if not parsed_via_xml:
        # Order-independent attribute fallback (handles fragments without xmlns declarations)
        for attrs in re.findall(r"SimpleItem\b([^>]+)>", xml_text):
            m_name = re.search(r'\bName\s*=\s*["\']([^"\']+)["\']', attrs)
            m_val = re.search(r'\bValue\s*=\s*["\']([^"\']+)["\']', attrs)
            if not (m_name and m_val):
                continue
            hit = _classify_onvif_item(m_name.group(1), m_val.group(1))
            if not hit:
                continue
            if hit[0] == "human":
                found_human = hit
            elif not found_motion:
                found_motion = hit

    if found_human:
        return [found_human]
    return [found_motion] if found_motion else []


def _parse_go2rtc_streams(streams: dict) -> dict:
    """Extract (user, password, is_hashed) per cam_id from go2rtc /api/streams JSON."""
    parsed = {}
    for name, info in (streams or {}).items():
        m = re.match(r"^(cam_\d+)_(high|low)$", name)
        if not m:
            continue
        cam_id, qual = m.group(1), m.group(2)
        for prod in info.get("producers") or []:
            u = urllib.parse.urlsplit(prod.get("url", ""))
            if not u.hostname or u.hostname == "127.0.0.1":
                continue
            mp = re.search(r"user=([^_&]+)_password=([^_&]+)", u.path)
            if mp:
                parsed[cam_id] = (urllib.parse.unquote(mp.group(1)), urllib.parse.unquote(mp.group(2)), True)
            elif u.password and (cam_id not in parsed or qual == "high"):
                parsed[cam_id] = (u.username or "admin", urllib.parse.unquote(u.password), True)
    return parsed


def _fetch_go2rtc_creds_cached() -> dict:
    """Read camera creds in-memory from local go2rtc API (never persisted or logged)."""
    now = time.time()
    with _go2rtc_lock:
        if now - _go2rtc_cache["ts"] < 300 and _go2rtc_cache["creds"]:
            return dict(_go2rtc_cache["creds"])
    parsed = {}
    try:
        req = urllib.request.Request(GO2RTC_STREAMS_URL, headers={"Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=4) as resp:
            streams = json.loads(resp.read().decode("utf-8", errors="replace"))
        parsed = _parse_go2rtc_streams(streams)
    except Exception as exc:
        logger.debug("[CCTV-ALARM] go2rtc lookup skipped: %s", exc)
    with _go2rtc_lock:
        if parsed:
            _go2rtc_cache["ts"], _go2rtc_cache["creds"] = now, parsed
        return dict(_go2rtc_cache["creds"])


def resolve_camera_creds(cam_id: str, cam_type: str) -> tuple:
    """Return (username, password, is_already_hashed) without logging secrets."""
    added = cctv_cameras.creds(cam_id)
    if added:
        return added[0], added[1], False
    num = cam_id.replace("cam_", "")
    if cam_type == "tapo":
        user = os.environ.get(f"TAPO_CAM_{num}_USER") or os.environ.get("TAPO_USER", "")
        pw = os.environ.get(f"TAPO_CAM_{num}_PASS") or os.environ.get("TAPO_PASS", "")
        if user and pw:
            return user, pw, False
    else:
        user = os.environ.get(f"ICSEE_CAM_{num}_USER") or os.environ.get("ICSEE_USER") or "admin"
        hashed = os.environ.get(f"ICSEE_CAM_{num}_HASH")
        if hashed:
            return user, hashed, True
        pw = os.environ.get(f"ICSEE_CAM_{num}_PASS") or os.environ.get("ICSEE_PASS")
        if pw:
            return user, pw, False
    return _fetch_go2rtc_creds_cached().get(cam_id, ("", "", False))


def _dvrip_send(sock, sid: int, seq: int, msg_id: int, payload: dict):
    body = (json.dumps(payload, separators=(",", ":")) + "\n\x00").encode("utf-8")
    sock.sendall(struct.pack("<BB2xIIBBHI", 0xFF, 0, sid, seq, 0, 0, msg_id, len(body)) + body)


def _dvrip_recv(sock, timeout: float = 3.0):
    sock.settimeout(timeout)
    rhdr = b""
    while len(rhdr) < 20:
        chunk = sock.recv(20 - len(rhdr))
        if not chunk: raise EOFError("DVRIP socket closed")
        rhdr += chunk
    _, _, sid, _, _, _, mid, length = struct.unpack("<BB2xIIBBHI", rhdr)
    if length > 1024 * 1024: raise ValueError(f"DVRIP packet too large: {length}")
    data = b""
    while len(data) < length:
        chunk = sock.recv(length - len(data))
        if not chunk: raise EOFError("DVRIP body closed")
        data += chunk
    txt = data.rstrip(b"\x00\r\n").decode("utf-8", errors="replace")
    try: return sid, mid, json.loads(txt)
    except Exception: return sid, mid, {"raw": txt[:200]}


def _dvrip_login(ip: str, user: str, pw_field: str):
    sock = socket.create_connection((ip, DVRIP_PORT), timeout=5.0)
    _dvrip_send(sock, 0, 0, 1000, {
        "EncryptType": "MD5", "LoginType": "DVRIP-Web", "PassWord": pw_field, "UserName": user,
    })
    _, _, resp = _dvrip_recv(sock, timeout=4.0)
    return sock, resp


def run_dvrip_session(ip: str, user: str, password: str, is_hashed: bool,
                      stop_event: threading.Event, on_status, on_event) -> float:
    """Run one DVRIP alarm session; returns recommended backoff seconds."""
    sock, resp = _dvrip_login(ip, user, password if is_hashed else sofia_hash(password))
    sid_int, sid_hex, seq = 0, "0x00000000", 0
    try:
        ret = resp.get("Ret")
        if ret == 205:
            on_status("locked", "Camera IP lock (cooling down 5m)")
            return 300.0
        if ret == 203 and not is_hashed:
            sock.close()
            sock, resp = _dvrip_login(ip, user, password)
            ret = resp.get("Ret")
        if ret != 100:
            on_status("error", f"DVRIP auth failed (Ret={ret})")
            return 120.0

        sid_hex = str(resp.get("SessionID") or "0x00000000")
        sid_int = int(sid_hex, 16)
        alive_iv = max(10, min(int(resp.get("AliveInterval", 20) or 20), 25))
        seq += 1
        _dvrip_send(sock, sid_int, seq, 1500, {"Name": "", "SessionID": sid_hex})
        on_status("connected", "DVRIP alarm guard active")
        last_ka = time.monotonic()

        while not stop_event.is_set():
            if time.monotonic() - last_ka >= alive_iv:
                seq += 1
                _dvrip_send(sock, sid_int, seq, 1006, {"Name": "KeepAlive", "SessionID": sid_hex})
                last_ka = time.monotonic()
            try:
                _, mid, pkt = _dvrip_recv(sock, timeout=2.0)
            except socket.timeout:
                continue
            if mid == 1504:
                info = pkt.get("AlarmInfo") if isinstance(pkt.get("AlarmInfo"), dict) else pkt
                if str(info.get("Status") or "Start").lower() == "stop":
                    continue
                ev_raw = str(info.get("Event") or pkt.get("Name") or "Alarm")
                on_event(classify_dvrip_event(ev_raw, info), ev_raw)
        return 5.0
    finally:
        if sid_int:
            try:
                _dvrip_send(sock, sid_int, seq + 1, 1002, {"Name": "", "SessionID": sid_hex})
            except Exception:
                pass
        try:
            sock.close()
        except Exception:
            pass


def _soap_envelope(action: str, to_url: str, user: str, password: str, body_xml: str) -> str:
    nonce = os.urandom(16)
    created = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    digest = base64.b64encode(hashlib.sha1(nonce + created.encode() + password.encode()).digest()).decode()
    nonce_b64 = base64.b64encode(nonce).decode()
    return (
        '<?xml version="1.0" encoding="utf-8"?>'
        '<s:Envelope xmlns:s="http://www.w3.org/2003/05/soap-envelope" '
        'xmlns:wsa="http://www.w3.org/2005/08/addressing" xmlns:tev="http://www.onvif.org/ver10/events/wsdl">'
        f'<s:Header><wsa:Action s:mustUnderstand="1">{action}</wsa:Action>'
        f'<wsa:To s:mustUnderstand="1">{to_url}</wsa:To>'
        '<wsse:Security s:mustUnderstand="1" '
        'xmlns:wsse="http://docs.oasis-open.org/wss/2004/01/oasis-200401-wss-wssecurity-secext-1.0.xsd" '
        'xmlns:wsu="http://docs.oasis-open.org/wss/2004/01/oasis-200401-wss-wssecurity-utility-1.0.xsd">'
        f'<wsse:UsernameToken><wsse:Username>{user}</wsse:Username>'
        '<wsse:Password Type="http://docs.oasis-open.org/wss/2004/01/oasis-200401-wss-username-token-profile-1.0#PasswordDigest">'
        f'{digest}</wsse:Password>'
        '<wsse:Nonce EncodingType="http://docs.oasis-open.org/wss/2004/01/oasis-200401-wss-soap-message-security-1.0#Base64Binary">'
        f'{nonce_b64}</wsse:Nonce><wsu:Created>{created}</wsu:Created></wsse:UsernameToken></wsse:Security>'
        f'</s:Header><s:Body>{body_xml}</s:Body></s:Envelope>'
    )


def run_onvif_session(ip: str, user: str, password: str,
                      stop_event: threading.Event, on_status, on_event,
                      port: int = TAPO_ONVIF_PORT) -> float:
    """Subscribe to Tapo ONVIF PullPoint events and long-poll until error or stop."""
    ev_url = f"http://{ip}:{port}/onvif/service"
    headers = {"Content-Type": "application/soap+xml; charset=utf-8"}
    sess = requests.Session()
    try:
        sub_xml = _soap_envelope(
            "http://www.onvif.org/ver10/events/wsdl/EventPortType/CreatePullPointSubscriptionRequest",
            ev_url, user, password,
            "<tev:CreatePullPointSubscription><tev:InitialTerminationTime>PT300S</tev:InitialTerminationTime></tev:CreatePullPointSubscription>",
        )
        resp = sess.post(ev_url, data=sub_xml, headers=headers, timeout=6)
        if resp.status_code != 200:
            on_status("error", f"ONVIF subscribe HTTP {resp.status_code}")
            return 60.0
        m = re.search(r"<[^:]*:?Address[^>]*>([^<]+)</[^:]*:?Address>", resp.text)
        if not m:
            on_status("error", "ONVIF subscription address missing")
            return 60.0
        sub_url = m.group(1).strip()
        try:
            sync_xml = _soap_envelope(
                "http://www.onvif.org/ver10/events/wsdl/PullPointSubscription/SetSynchronizationPointRequest",
                sub_url, user, password, "<tev:SetSynchronizationPoint/>",
            )
            sess.post(sub_url, data=sync_xml, headers=headers, timeout=5)
        except Exception:
            pass
        on_status("connected", "ONVIF PullPoint active")
        pull_act = "http://www.onvif.org/ver10/events/wsdl/PullPointSubscription/PullMessagesRequest"
        pull_body = "<tev:PullMessages><tev:Timeout>PT10S</tev:Timeout><tev:MessageLimit>20</tev:MessageLimit></tev:PullMessages>"
        renew_act = "http://docs.oasis-open.org/wsn/bw-2/SubscriptionManager/RenewRequest"
        renew_body = '<wsnt:Renew xmlns:wsnt="http://docs.oasis-open.org/wsn/b-2"><wsnt:TerminationTime>PT300S</wsnt:TerminationTime></wsnt:Renew>'
        last_renew = time.monotonic()

        while not stop_event.is_set():
            if time.monotonic() - last_renew >= 180.0:
                try:
                    rr = sess.post(sub_url, data=_soap_envelope(renew_act, sub_url, user, password, renew_body),
                                   headers=headers, timeout=6)
                    if rr.status_code != 200:
                        return 2.0
                    last_renew = time.monotonic()
                except Exception:
                    return 2.0
            asked = time.monotonic()
            r = sess.post(sub_url, data=_soap_envelope(pull_act, sub_url, user, password, pull_body),
                          headers=headers, timeout=16)
            if r.status_code != 200 or ":Fault>" in r.text or "<Fault>" in r.text:
                return 3.0
            events = parse_onvif_events(r.text)
            if events:
                for kind, raw in events:
                    on_event(kind, raw)
            elif "NotificationMessage" in r.text:
                logger.info("[CCTV-ALARM] Unmatched Tapo ONVIF message: %s", re.sub(r"\s+", " ", r.text)[:300])
            gap = ONVIF_MIN_GAP - (time.monotonic() - asked)
            if gap > 0:
                stop_event.wait(gap)
        return 3.0
    finally:
        sess.close()
