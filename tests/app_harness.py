"""Loads the real app.py with no hardware, network, SSH, shell or background threads.

app.py acts on import (relays, threads, log files), so its source is run with BASE_DIR moved
to a temp folder and every way out of the process replaced by a mock. `blocked` records each
attempt to start a process, so tests can prove nothing was run.
"""
import os
import subprocess
import sys
import tempfile
import threading
import types
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STUBS = ("psutil", "paramiko", "wiringpi", "tinytuya", "fastdotcom", "gtts", "cv2", "librouteros",
         "paho", "paho.mqtt", "paho.mqtt.client", "websocket", "websockets", "spotipy", "goodwe",
         "pywebpush", "pychromecast", "zeroconf")
FOLDERS = ("config", "data", "logs", "mikrotik", "solar", "tuya", "audio", "timelapse", "backup", "static")
REAL_THREAD_START = threading.Thread.start  # load() switches threads off; a test may need them back
_loaded = None


def _blocked(*_a, **_k):
    raise RuntimeError("blocked in tests")


def load():
    """Returns (module, flask app). Loaded once per test run."""
    global _loaded
    if _loaded:
        return _loaded
    base = tempfile.mkdtemp(prefix="opi-test-")
    for name in FOLDERS:
        os.makedirs(os.path.join(base, name))
    os.symlink(os.path.join(ROOT, "templates"), os.path.join(base, "templates"))
    with open(os.path.join(ROOT, "app.py"), encoding="utf-8") as f:
        source = f.read().replace("/home/orangepi/flask", base)
    sys.path.insert(0, ROOT)
    for name in STUBS:
        sys.modules.setdefault(name, mock.MagicMock(name=name))
    env = {k: os.environ[k] for k in ("PATH", "HOME", "TMPDIR") if k in os.environ}
    env.update(FLASK_SECRET_KEY="test-only", SECRET_KEY="test-only")
    for p in (mock.patch.dict(os.environ, env, clear=True),
              mock.patch.object(threading.Thread, "start", lambda self: None),
              mock.patch.object(subprocess, "run", _blocked),
              mock.patch.object(subprocess, "Popen", _blocked),
              mock.patch.object(subprocess, "check_output", _blocked),
              mock.patch.object(os, "system", _blocked),
              mock.patch.object(os, "_exit", _blocked),
              mock.patch("socket.socket.connect", _blocked),
              mock.patch("socket.create_connection", _blocked),
              mock.patch("requests.sessions.Session.request", _blocked),
              mock.patch("time.sleep", lambda *_: None)):
        p.start()
    module = types.ModuleType("opi_app")
    module.__file__ = os.path.join(base, "app.py")
    sys.modules["opi_app"] = module
    exec(compile(source, "app.py", "exec"), module.__dict__)
    module.app.config["TESTING"] = False
    _loaded = (module, module.app)
    return _loaded
