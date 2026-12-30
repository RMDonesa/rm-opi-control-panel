"""Checks a camera before it is added: is the login right, and which video address answers?

Returns the go2rtc source lines for nas/cctv_camera.sh. These hold the login: never log them.
"""
import hashlib
import re
import socket
import urllib.parse

import cctv_clients

RTSP_PORT = 554
TIMEOUT = 5.0


class ProbeError(Exception):
    """Shown to the user as is."""


def _rtsp_request(ip: str, url: str, auth: str = "") -> str:
    req = f"DESCRIBE {url} RTSP/1.0\r\nCSeq: 1\r\nAccept: application/sdp\r\n{auth}\r\n"
    with socket.create_connection((ip, RTSP_PORT), timeout=TIMEOUT) as sock:
        sock.settimeout(TIMEOUT)
        sock.sendall(req.encode())
        data = b""
        while len(data) < 65536:
            try:
                chunk = sock.recv(4096)
            except socket.timeout:
                break
            if not chunk:
                break
            data += chunk
            head, sep, body = data.partition(b"\r\n\r\n")
            size = re.search(rb"content-length:\s*(\d+)", head, re.I)
            if sep and len(body) >= int(size.group(1) if size else 0):
                break
    return data.decode("utf-8", errors="replace")


def _digest(reply: str, url: str, user: str, password: str) -> str:
    found = dict(re.findall(r'(realm|nonce)="([^"]*)"', reply))
    if "nonce" not in found:
        return ""
    md5 = lambda text: hashlib.md5(text.encode()).hexdigest()  # noqa: E731 (RTSP digest needs MD5)
    answer = md5(f"{md5(f'{user}:' + found.get('realm', '') + f':{password}')}:{found['nonce']}:{md5(f'DESCRIBE:{url}')}")
    return (f'Authorization: Digest username="{user}", realm="{found.get("realm", "")}", '
            f'nonce="{found["nonce"]}", uri="{url}", response="{answer}"\r\n')


def rtsp_has_video(ip: str, path: str, user: str = "", password: str = "") -> bool:
    url = f"rtsp://{ip}:{RTSP_PORT}/{path}"
    reply = _rtsp_request(ip, url)
    if " 401" in reply.split("\r\n", 1)[0] and user:
        auth = _digest(reply, url, user, password)
        reply = _rtsp_request(ip, url, auth) if auth else reply
    return " 200" in reply.split("\r\n", 1)[0] and "m=video" in reply


def _h264_copy(cam_id: str) -> str:
    """H.264 copy of the low stream, made by the NAS graphics chip; go2rtc runs it only for HEVC cameras.

    Needs /dev/dri in the go2rtc container (docs/SETUP.md, "Camera conversion on the NAS graphics chip").
    """
    return f"low ffmpeg:{cam_id}_low#video=h264#hardware=vaapi"


def _icsee(cam_id: str, ip: str, user: str, password: str) -> list:
    hashed = cctv_clients.sofia_hash(password)
    try:
        sock, reply = cctv_clients._dvrip_login(ip, user, hashed)
        sock.close()
    except (OSError, EOFError, ValueError):
        raise ProbeError(f"No iCSee camera answers at {ip}. Check the IP and that the camera is on.")
    if reply.get("Ret") == 205:
        raise ProbeError("The camera locked itself after wrong logins. Wait 5 minutes, then try again.")
    if reply.get("Ret") != 100:
        raise ProbeError("The camera refused this username or password.")
    base = f"user={user}_password={hashed}"
    for channel in (0, 1):
        path = f"{base}_channel={channel}_stream=%d&onvif=0.sdp?real_stream"
        if rtsp_has_video(ip, path % 0) and rtsp_has_video(ip, path % 1):
            url = f"rtsp://{ip}:{RTSP_PORT}/{path}"
            login = f"{urllib.parse.quote(user, safe='')}:{urllib.parse.quote(password, safe='')}"
            return [f"high {url % 0}", f"low {url % 1}",
                    _h264_copy(cam_id),  # used only if the camera sends HEVC
                    f"audio ffmpeg:{cam_id}_low#audio=aac",
                    f"talk dvrip://{login}@{ip}:34567?backchannel=1"]
    raise ProbeError("The login is right, but the camera gave no video.")


def _tapo(cam_id: str, ip: str, user: str, password: str) -> list:
    try:
        ok = rtsp_has_video(ip, "stream1", user, password) and rtsp_has_video(ip, "stream2", user, password)
    except OSError:
        raise ProbeError(f"No Tapo camera answers at {ip}. Check the IP and that the camera is on.")
    if not ok:
        raise ProbeError("The camera refused this login. Use the Camera Account from the Tapo app "
                         "(Advanced settings), not your Tapo email.")
    login = f"{urllib.parse.quote(user, safe='')}:{urllib.parse.quote(password, safe='')}"
    return [f"high rtsp://{login}@{ip}:554/stream1", f"low rtsp://{login}@{ip}:554/stream2",
            _h264_copy(cam_id), f"audio ffmpeg:{cam_id}_low#audio=aac"]


def sources(cam_id: str, cam_type: str, ip: str, user: str, password: str, remote: bool = False) -> list:
    try:
        lines = (_tapo if cam_type == "tapo" else _icsee)(cam_id, ip, user, password)
    except OSError:
        raise ProbeError(f"The camera at {ip} stopped answering. Try again.")
    if remote:  # HD as H.264 for every browser, and smaller: full size took 9 Mbit/s for Redtop Main
        lines.insert(1, f"high ffmpeg:{cam_id}_high#video=h264#hardware=vaapi#width=1280")
    return lines
