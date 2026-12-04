"""Wake the Nest Hub so Spotify lists it as a Connect device.

Unofficial, same handshake as the maintained spotcast fork (Mincka/spotcast, 2026):
launch the Spotify Cast app, send getInfo, trade the Hub's clientID for a device-auth
token (using the desktop-client token from spotify_desktop.py), then addUser.
It may break without notice when Spotify changes this; play() then shows the
"say 'Hey Google, play Spotify'" message.
"""
import hashlib
import json
import threading

import requests

import spotify_desktop

APP_ID = "CC32E753"
NAMESPACE = "urn:x-cast:com.spotify.chromecast.secure.v1"
DEVICE_AUTH_URL = "https://spclient.wg.spotify.com/device-auth/v1/refresh"


class WakeError(Exception):
    pass


def device_auth(token, client_id, device_id):
    """Trade the Hub's clientID/deviceID for the blob the Spotify Cast app accepts."""
    try:
        r = requests.post(DEVICE_AUTH_URL, timeout=12,
                          data=json.dumps({"clientId": client_id, "deviceId": device_id}),
                          headers={"authorization": f"Bearer {token}",
                                   "content-type": "text/plain;charset=UTF-8"})
        blob = r.json().get("accessToken") if r.status_code < 300 else None
    except (requests.RequestException, ValueError):
        raise WakeError("Spotify device-auth did not answer")
    if not blob:
        raise WakeError(f"Spotify device-auth refused ({r.status_code})")
    return blob


class Handshake:
    """The message exchange, kept free of pychromecast so it can be tested."""

    def __init__(self, name, send, refresh, token):
        self.name, self.send, self.refresh, self.token = name, send, refresh, token
        self.device_id = hashlib.md5(name.encode()).hexdigest()
        self.done, self.error = threading.Event(), None

    def on_launched(self, *_):
        self.send({"type": "getInfo", "payload": {"remoteName": self.name,
                                                  "deviceID": self.device_id,
                                                  "deviceAPI_isGroup": False}})

    def _fail(self, msg):
        self.error = msg
        self.done.set()

    def on_message(self, data):
        kind, payload = data.get("type"), data.get("payload") or {}
        if kind == "getInfoResponse":
            self.device_id = payload.get("deviceID") or self.device_id
            try:
                blob = self.refresh(self.token, payload.get("clientID"), self.device_id)
            except WakeError as e:
                return self._fail(str(e))
            self.send({"type": "addUser", "payload": {"blob": blob, "tokenType": "accessToken"}})
        elif kind == "addUserResponse":
            self.done.set()
        elif kind == "addUserError":
            self._fail("The Hub refused the Spotify sign-in")


def wake_hub(hub_ip, timeout=15):
    """Start Spotify on the Hub and register it. Returns its Spotify Connect device id."""
    try:
        token = spotify_desktop.access_token()
    except spotify_desktop.DesktopAuthError as e:
        raise WakeError(str(e))
    try:
        import pychromecast
        from pychromecast.controllers import BaseController
    except ImportError:
        raise WakeError("pychromecast is not installed")

    cast = None
    try:
        # Connecting by IP alone leaves the name empty; the handshake needs it.
        info = pychromecast.dial.get_device_info(hub_ip, timeout=timeout)
        if not info or not info.friendly_name:
            raise WakeError(f"No Cast device answered at {hub_ip}")
        name = info.friendly_name
        cast = pychromecast.get_chromecast_from_host(
            (hub_ip, 8009, info.uuid, info.model_name, name), tries=1, timeout=timeout)
        cast.wait(timeout=timeout)

        class _Ctl(BaseController):
            def __init__(self):
                super().__init__(NAMESPACE, APP_ID)

            def receive_message(self, _message, data):
                hs.on_message(data)
                return True

        ctl = _Ctl()
        hs = Handshake(name, send=lambda m: ctl.send_message(m), refresh=device_auth, token=token)
        cast.register_handler(ctl)
        ctl.launch(callback_function=hs.on_launched)
        if not hs.done.wait(timeout):
            raise WakeError("The Hub did not answer the Spotify wake-up")
        if hs.error:
            raise WakeError(hs.error)
        return hs.device_id
    except WakeError:
        raise
    except Exception as e:
        raise WakeError(f"Could not reach the Hub at {hub_ip} ({type(e).__name__})")
    finally:
        if cast is not None:
            try:
                cast.disconnect(timeout=2)
            except Exception:
                pass
