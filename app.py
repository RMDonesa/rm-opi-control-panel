import os
import sys
import time
import gzip
import hmac
import json
import csv
import base64
import socket
import logging
import atexit
import re
import ipaddress
import threading
import subprocess
import shlex
from logging.handlers import RotatingFileHandler
from datetime import datetime, timedelta
from collections import deque
from functools import lru_cache
from threading import Thread, Timer

# Third-party integrations
import psutil
import paramiko
import wiringpi
import tinytuya
import requests
import fastdotcom
import cv2
import numpy as np
from flask import Flask, g, render_template, request, jsonify, Response, send_from_directory, session, make_response, redirect
from google.oauth2 import id_token
from google.auth.transport import requests as google_requests
from werkzeug.middleware.proxy_fix import ProxyFix
from werkzeug.utils import safe_join
from sems_client import DirectSEMS
import solar_alarms
import solar_available
import solar_health
import solar_load_advisor
from librouteros import connect

# Custom module imports
from net_monitor import load_net_monitor_config, save_net_monitor_config, start_net_monitor
import jw_charge
import access_control
import asset_bundle
import safe_fields
import voucher_store
import redtop_watch
from auth_sessions import AuthSessions, RequestAwareSessionInterface
import monster_voice
import tts_engine
import tts_phrases
import nas_backup_status
import nas_overview
import mikrotik_overview
import ruijie_actions
import ruijie_seen
import ruijie_wifi
import cctv_alarm
import cctv_clip
import cctv_emergency
import obico_power
import printer_videos
import ntfy_alerts
import cctv_ptz
import cctv_ptz_home
import view_as
import cctv_audio_levels
import cctv_audio
import cctv_record
import printer_timelapse
import cctv_cameras
import cctv_cameras_admin
import hotspot_enroll
import alert_routes
import billing_gate
import movies_gate
import quick_controls

# ==============================================================================
# 1. HARDWARE CORE & INITIALIZATION (WiringPi & Relays)
# ==============================================================================

BASE_DIR = '/home/orangepi/flask'

# Initialize WiringPi
try:
    wiringpi.wiringPiSetup()
except Exception as e:
    print(f"[WARN] WiringPi init skipped/failed: {e}")

# MikroTik connection details
MT_ROUTERS = {
    "home": "10.0.100.1",
    "redtop": "10.0.0.1"
}
MT_HOST = MT_ROUTERS["home"]
MT_USER = os.environ.get("MT_USER")
MT_PASS = os.environ.get("MT_PASS")
MT_SSH_KEY = os.environ.get("MT_SSH_KEY", "/root/.ssh/hapax2_ed25519")  # router key login; password stays as fallback

# --- GOOGLE OAUTH SECURITY WHITELIST ---
GOOGLE_CLIENT_ID = os.environ.get("GOOGLE_CLIENT_ID", "")

def _parse_pairs(raw):
    """Parse "a:b,c:d" style env values into a list of field lists."""
    return [item.strip().split(":") for item in raw.split(",") if item.strip()]

# WHITELISTED_USERS="you@example.com:admin,family@example.com:member"
WHITELISTED_USERS = {f[0]: (f[1] if len(f) > 1 else "member") for f in _parse_pairs(os.environ.get("WHITELISTED_USERS", ""))}
ADMIN_EMAILS = [e for e, role in WHITELISTED_USERS.items() if role == "admin"]

# Create a global flag to pause the solar thread
SOLAR_POLLING_ACTIVE = True

def get_api(target="home"):
    host = MT_ROUTERS.get(target, MT_ROUTERS["home"])
    return connect(username=MT_USER, password=MT_PASS, host=host)

# Relay pin mappings using wPi numbers
relay_pins = {    
    1: 3,   # GPIO 2 for PH2 (wPi pin 3)
    2: 4,   # GPIO 3 for PH3 (wPi pin 4)
    3: 6,   # GPIO 11 for PC11 (wPi pin 6)
    4: 9,   # GPIO 15 for PC15 (wPi pin 9)
    5: 10,  # GPIO 14 for PC14 (wPi pin 10)
    6: 13,  # GPIO 7 for PC7 (wPi pin 13)
    7: 15,  # GPIO 9 for PH9 (wPi pin 15)
    8: 16,  # GPIO 10 for PC10 (wPi pin 16)
}

CONFIG_FILE = os.path.join(BASE_DIR, 'config/battery_config.json')

# Start the monitoring thread with proper wiringpi and relay_pins
start_net_monitor(relay_pins, wiringpi)

# Set the direction to OUTPUT for each relay pin and turn them OFF initially
for pin in relay_pins.values():
    wiringpi.pinMode(pin, wiringpi.OUTPUT)
    wiringpi.digitalWrite(pin, wiringpi.HIGH)  # HIGH = OFF for active-low relays

# Cleanup function to release GPIO lines
def cleanup_gpio():
    print("GPIO cleanup completed.")

# Register cleanup function to be called on exit
atexit.register(cleanup_gpio)

# Global layout variables maps
battery_settings = {}

# ==============================================================================
# 2. FLASK APP CONFIGURATION & SYSTEM LOGGER
# ==============================================================================

BASE_DIR = '/home/orangepi/flask'
app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, 'templates'),
    static_folder=os.path.join(BASE_DIR, 'static')
)

app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 86400

_GZIP_TYPES = ('text/html', 'text/css', 'application/javascript', 'text/javascript', 'application/json', 'image/svg+xml')

# Static files come from send_file (direct passthrough), so the gzip step below used to
# skip them: scripts.js, chart.min.js and the CSS went out uncompressed (~620 KB).
# Compress each file once at level 9 and keep it in memory until the file changes.
_STATIC_GZ_CACHE = {}
_STATIC_GZ_LOCK = threading.Lock()
_STATIC_GZ_MAX_BYTES = 2 * 1024 * 1024


def _gzip_static_file(rel_path):
    full = safe_join(app.static_folder, rel_path)
    if not full:
        return None
    try:
        st = os.stat(full)
    except OSError:
        return None
    if st.st_size <= 1024 or st.st_size > _STATIC_GZ_MAX_BYTES:
        return None
    key = (st.st_mtime_ns, st.st_size)
    with _STATIC_GZ_LOCK:
        hit = _STATIC_GZ_CACHE.get(full)
    if hit and hit[0] == key:
        return hit[1]
    with open(full, 'rb') as fh:
        gz = gzip.compress(fh.read(), compresslevel=9)
    with _STATIC_GZ_LOCK:
        _STATIC_GZ_CACHE[full] = (key, gz)
    return gz


@app.after_request
def allow_service_worker(response):
    """static/sw.js may control the whole panel, not only /static/."""
    if request.path == '/static/sw.js':
        response.headers['Service-Worker-Allowed'] = '/'
    return response


@app.after_request
def compress_response(response):
    if (
        response.status_code == 200
        and response.direct_passthrough
        and request.path.startswith('/static/')
        and 'Content-Encoding' not in response.headers
        and 'Range' not in request.headers
        and 'gzip' in request.headers.get('Accept-Encoding', '').lower()
        and any(response.mimetype.startswith(t) for t in _GZIP_TYPES)
    ):
        gz = _gzip_static_file(request.path[len('/static/'):])
        if gz is not None:
            response.close()
            response.direct_passthrough = False
            response.set_data(gz)
            response.headers['Content-Encoding'] = 'gzip'
            response.headers['Content-Length'] = str(len(gz))
            response.headers.add('Vary', 'Accept-Encoding')
            # Same tag, marked weak (what nginx does): the bytes differ from the
            # identity file, but If-None-Match still matches so revalidation gets 304.
            etag, _weak = response.get_etag()
            if etag:
                response.set_etag(etag, weak=True)
        return response
    if (
        response.status_code == 200
        and not response.direct_passthrough
        and not request.path.startswith('/cctv/')
        and 'Content-Encoding' not in response.headers
        and 'gzip' in request.headers.get('Accept-Encoding', '').lower()
        and any(response.mimetype.startswith(t) for t in _GZIP_TYPES)
    ):
        data = response.get_data()
        if len(data) > 1024:
            compressed = gzip.compress(data, compresslevel=4)
            response.set_data(compressed)
            response.headers['Content-Encoding'] = 'gzip'
            response.headers['Content-Length'] = str(len(compressed))
            response.headers.add('Vary', 'Accept-Encoding')
    return response


# Short in-memory TTL cache for slow external GET routes (MikroTik, NAS, Tuya).
# Never cache mutating POSTs; invalidate affected keys on POST.
_TTL_CACHE = {}
_TTL_CACHE_LOCK = threading.Lock()


def _cache_get(key):
    now = time.monotonic()
    with _TTL_CACHE_LOCK:
        entry = _TTL_CACHE.get(key)
        if entry and entry[0] > now:
            return entry[1]
    return None


def _cache_set(key, value, ttl_seconds):
    with _TTL_CACHE_LOCK:
        _TTL_CACHE[key] = (time.monotonic() + ttl_seconds, value)
    return value


def _cache_peek(key, max_stale):
    """The saved value even if it ran out, up to max_stale seconds ago; else None."""
    now = time.monotonic()
    with _TTL_CACHE_LOCK:
        entry = _TTL_CACHE.get(key)
        if entry and entry[0] + max_stale > now:
            return entry[1]
    return None


_REFRESHING = set()
_REFRESHING_LOCK = threading.Lock()


def _cached_or_refresh(key, view, max_stale=60):
    """Never waits: the saved value now, with one background call to `view` (a route that
    fills `key`) when it ran out. None while nothing recent enough is known."""
    fresh = _cache_get(key)
    if fresh is not None:
        return fresh

    def work():
        try:
            with app.app_context():
                view()
        except Exception as e:
            logger.error(f"[CACHE REFRESH] {key}: {e}")
        finally:
            with _REFRESHING_LOCK:
                _REFRESHING.discard(key)

    with _REFRESHING_LOCK:
        start = key not in _REFRESHING
        _REFRESHING.add(key)
    if start:
        try:
            threading.Thread(target=work, name=f'Refresh-{key}', daemon=True).start()
        except RuntimeError as e:
            logger.error(f"[CACHE REFRESH] {key}: {e}")
            with _REFRESHING_LOCK:
                _REFRESHING.discard(key)
    return _cache_peek(key, max_stale)


def _cache_invalidate(*keys):
    with _TTL_CACHE_LOCK:
        for k in keys:
            _TTL_CACHE.pop(k, None)


# Enforce explicit header fixing loops to catch upstream proxy configurations
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)

app.config['SECRET_KEY'] = os.environ.get("FLASK_SECRET_KEY")
# Remember-me: 30-day cookie, re-issued on every request (sliding expiry), so
# family members rarely sign in again. Secure is set per request (HTTPS only).
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=30)
app.config['SESSION_REFRESH_EACH_REQUEST'] = True
app.config['SESSION_COOKIE_NAME'] = 'opi_session'
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['SESSION_COOKIE_SECURE'] = False  # fallback only; see RequestAwareSessionInterface
app.session_interface = RequestAwareSessionInterface()
auth_sessions = AuthSessions(os.path.join(BASE_DIR, 'data/auth_sessions.json'),
                             app.config['PERMANENT_SESSION_LIFETIME'].total_seconds())

@app.before_request
def enforce_auth_session():
    """Drop a session whose login was revoked (logout) or expired server-side."""
    if 'user_role' not in session:
        return
    sid = session.get('sid')
    if sid is None:
        # Signed in before this registry existed: register once, stay signed in.
        session['sid'] = auth_sessions.create(session.get('user_email', ''))
        session.permanent = True
    elif not auth_sessions.is_active(sid):
        session.clear()

# Deny by default (see access_control.py). Must stay between the two checks around it: it needs
# the validated session above, and the real Host header that the fallback below overwrites.
access_control.init_app(app)
page_bundle = asset_bundle.init_app(app)

@app.before_request
def enforce_proxy_host_fallback():
    if request.headers.get('X-Forwarded-Host') == 'None' or not request.headers.get('X-Forwarded-Host'):
        request.environ['HTTP_HOST'] = 'opi.rmdonesa.com'
        request.environ['SERVER_NAME'] = 'opi.rmdonesa.com'

# Set up a rotating file handler
handler = logging.handlers.RotatingFileHandler(os.path.join(BASE_DIR, 'logs/error.logs'), maxBytes=10**6, backupCount=3)

# Configure logging with the handler
logging.basicConfig(handlers=[handler], level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger()

# --- REFERENCE LINE: LOGGER HIJACK STARTS HERE ---
class LoggerWriter:
    def __init__(self, level):
        self.level = level
    def write(self, message):
        if message.strip():
            self.level(message.strip())
    def flush(self):
        pass

sys.stdout = LoggerWriter(logger.info)
sys.stderr = LoggerWriter(logger.error)
# --- REFERENCE LINE: LOGGER HIJACK ENDS HERE ---

# Path to the fan settings file
FAN_SETTINGS_FILE = os.path.join(BASE_DIR, "config/fan_settings.json")
INV_FAN_SETTINGS_FILE = os.path.join(BASE_DIR, "config/inverter_fan_settings.json")

def load_inv_fan_settings():
    default_cfg = {
        "device_id": "",
        "dp": 1,
        "min_temp": 40,
        "max_temp": 50,
        "fan_on_time": 10,
        "fan_off_time": 5,
        "fan_enabled": True
    }
    if os.path.exists(INV_FAN_SETTINGS_FILE):
        try:
            with open(INV_FAN_SETTINGS_FILE, 'r') as f:
                data = json.load(f)
                default_cfg.update(data)
                return default_cfg
        except Exception:
            return default_cfg
    return default_cfg

def save_inv_fan_settings(settings):
    with open(INV_FAN_SETTINGS_FILE, 'w') as f:
        json.dump(settings, f, indent=4)

inv_fan_is_on = False

def monitor_inverter_fan():
    global inv_fan_is_on, solar_live_data
    while True:
        cfg = load_inv_fan_settings()
        dev_id = cfg.get("device_id")
        dp = int(cfg.get("dp", 1))

        if not cfg.get("fan_enabled", True) or not dev_id:
            time.sleep(15)
            continue

        inv_temp = float(solar_live_data.get("inv_temp", 0.0) or 0.0)
        
        if inv_temp > 0.0:
            if inv_temp >= cfg["max_temp"] and not inv_fan_is_on:
                trigger_inv_tuya_device(dev_id, dp, True)
                inv_fan_is_on = True
                on_mins = int(cfg.get("fan_on_time", 10))
                if on_mins > 0:
                    time.sleep(on_mins * 60)
                    trigger_inv_tuya_device(dev_id, dp, False)
                    inv_fan_is_on = False
                    cooldown = int(cfg.get("fan_off_time", 5))
                    if cooldown > 0:
                        time.sleep(cooldown * 60)
            elif inv_temp <= cfg["min_temp"] and inv_fan_is_on:
                trigger_inv_tuya_device(dev_id, dp, False)
                inv_fan_is_on = False

        time.sleep(15)

def trigger_inv_tuya_device(device_id, dp, state):
    try:
        with open(DEVICES_FILE) as f:
            devices = json.load(f)
        device = next((d for d in devices if d['id'] == device_id), None)
        if not device or 'ip' not in device or 'key' not in device:
            logger.error(f"[TUYA] Device {device_id} missing IP/key")
            return False
        for attempt in range(1, 4):
            try:
                dev = tinytuya.OutletDevice(device_id, device['ip'], device['key'])
                dev.set_version(float(device.get('version', 3.3)))
                dev.set_socketTimeout(3)
                dev.set_status(state, dp)
                time.sleep(0.4)
                st = dev.status()
                dps = st.get('dps', {}) if isinstance(st, dict) else {}
                if str(dp) in dps and bool(dps[str(dp)]) == bool(state):
                    return True
            except Exception as inner_e:
                logger.warning(f"[TUYA] Attempt {attempt}/3 failed for {device_id}: {inner_e}")
                time.sleep(0.5)
        logger.error(f"[TUYA] Could not verify state={state} on {device_id} dp={dp} after 3 attempts")
        return False
    except Exception as e:
        logger.error(f"[INV FAN TUYA] Failed command: {e}")
        return False
file_not_found_logged = False

def load_fan_settings():
    global file_not_found_logged
    
    if os.path.exists(FAN_SETTINGS_FILE):
        try:
            with open(FAN_SETTINGS_FILE, 'r') as file:
                data = json.load(file)
                if "fan_enabled" not in data:
                    data["fan_enabled"] = True
                return data
        except (json.JSONDecodeError, KeyError) as e:
            print(f"Error loading or decoding {FAN_SETTINGS_FILE}: {str(e)}")
            return {
                "min_temp": 30,
                "max_temp": 70,
                "fan_on_time": 5,
                "fan_off_time": 10,
                "fan_enabled": True
            }
    else:
        if not file_not_found_logged:
            print(f"{FAN_SETTINGS_FILE} does not exist. Returning default settings.")
            file_not_found_logged = True  
        return {
            "min_temp": 30,
            "max_temp": 70,
            "fan_on_time": 5,
            "fan_off_time": 10,
            "fan_enabled": True
        }

def save_fan_settings(settings):
    with open(FAN_SETTINGS_FILE, 'w') as file:
        json.dump(settings, file)

current_cpu_temp = None

cpu_fan_on_until = 0.0
cpu_fan_off_until = 0.0

def monitor_fan():
    global current_cpu_temp, cpu_fan_on_until, cpu_fan_off_until
    while True:
        try:
            fan_settings = load_fan_settings()
            pin = relay_pins.get(7)
            now = time.time()

            if not fan_settings.get("fan_enabled", True):
                cpu_fan_on_until = 0.0
                cpu_fan_off_until = 0.0
                if pin is not None:
                    wiringpi.digitalWrite(pin, wiringpi.HIGH)
                time.sleep(5)
                continue

            cpu_temp = None
            try:
                temps = psutil.sensors_temperatures()
                if 'cpu_thermal' in temps and temps['cpu_thermal']:
                    cpu_temp = temps['cpu_thermal'][0].current
                else:
                    for entries in temps.values():
                        if entries:
                            cpu_temp = entries[0].current
                            break
            except Exception:
                cpu_temp = None

            if cpu_temp is not None:
                current_cpu_temp = cpu_temp
                max_t = float(fan_settings.get("max_temp", 52))
                min_t = float(fan_settings.get("min_temp", 45))
                on_mins = float(fan_settings.get("fan_on_time", 0) or 0)
                off_mins = float(fan_settings.get("fan_off_time", 0) or 0)

                if pin is not None:
                    is_low = (wiringpi.digitalRead(pin) == wiringpi.LOW)
                    if is_low and cpu_fan_on_until > 0 and now >= cpu_fan_on_until:
                        wiringpi.digitalWrite(pin, wiringpi.HIGH)
                        cpu_fan_on_until = 0.0
                        if off_mins > 0:
                            cpu_fan_off_until = now + (off_mins * 60.0)
                        logger.info(f"[CPU FAN] Relay 7 OFF after on-time ({cpu_temp:.1f}°C)")
                    elif cpu_temp >= max_t and now >= cpu_fan_off_until and not is_low:
                        wiringpi.digitalWrite(pin, wiringpi.LOW)
                        if on_mins > 0:
                            cpu_fan_on_until = now + (on_mins * 60.0)
                        logger.info(f"[CPU FAN] Relay 7 ON ({cpu_temp:.1f}°C >= {max_t}°C)")
                    elif cpu_temp <= min_t and is_low and cpu_fan_on_until == 0.0:
                        wiringpi.digitalWrite(pin, wiringpi.HIGH)
                        logger.info(f"[CPU FAN] Relay 7 OFF ({cpu_temp:.1f}°C <= {min_t}°C)")
        except Exception as e:
            logger.error(f"[CPU FAN] Loop error: {e}")

        time.sleep(10)

# ==============================================================================
# 3. CORE TELEMETRY PARSERS & INFRASTRUCTURE DATA LOADER CONFIGS
# ==============================================================================

NAS_STATE_FILE = os.path.join(BASE_DIR, "config/nas_state.json")

def get_nas_work_mode():
    if os.path.exists(NAS_STATE_FILE):
        try:
            with open(NAS_STATE_FILE, 'r') as f:
                return json.load(f).get('work_mode', False)
        except Exception:
            return False
    return False

def set_nas_work_mode(state):
    try:
        with open(NAS_STATE_FILE, 'w') as f:
            json.dump({'work_mode': state}, f)
    except Exception as e:
        print(f"Error saving NAS state: {e}")

def get_cached_cpu_temp():
    try:
        return psutil.sensors_temperatures()['cpu_thermal'][0].current
    except (KeyError, IndexError) as e:
        logger.error("Error fetching CPU temperature: %s", e)
        return None

def get_system_resources():
    cpu_usage = psutil.cpu_percent(interval=None)  
    memory = psutil.virtual_memory()
    memory_usage = memory.percent  
    disk = psutil.disk_usage('/')
    disk_usage = disk.percent  
    try:
        cpu_temp = psutil.sensors_temperatures()['cpu_thermal'][0].current
    except (KeyError, IndexError):
        cpu_temp = None  
    swap = psutil.swap_memory()
    swap_usage = swap.percent
    network = psutil.net_io_counters()
    bytes_sent = network.bytes_sent
    bytes_recv = network.bytes_recv
    uptime_seconds = time.time() - psutil.boot_time()
    uptime = str(time.strftime("%H:%M:%S", time.gmtime(uptime_seconds)))

    return {
        "cpu_usage": cpu_usage,
        "memory_usage": memory_usage,
        "disk_usage": disk_usage,
        "cpu_temp": cpu_temp,
        "swap_usage": swap_usage,
        "bytes_sent": bytes_sent,
        "bytes_recv": bytes_recv,
        "uptime": uptime
    }

# --- BATTERY DISPATCH TIMERS ---

def save_battery_settings():
    try:
        serializable = {
            bid: {"cutoff_time": data.get("cutoff_time", 0)} 
            for bid, data in battery_settings.items()
        }
        with open(CONFIG_FILE, 'w') as f:
            json.dump(serializable, f)
        print(f"Saved battery settings to {CONFIG_FILE}")
    except Exception as e:
        print(f"Error saving battery settings: {e}")

def load_battery_settings():
    if not os.path.exists(CONFIG_FILE):
        print("No battery config found, using defaults.")
        return
    try:
        with open(CONFIG_FILE, 'r') as f:
            config = json.load(f)
            for bid in battery_settings:
                if str(bid) in config:
                    loaded_time = config[str(bid)].get("cutoff_time", 0)
                    battery_settings[bid]["cutoff_time"] = int(loaded_time)
                    print(f"Loaded Battery {bid}: {loaded_time}s")
    except Exception as e:
        print(f"Error loading battery settings: {e}")

load_battery_settings()

def log_event(message):
    print(message)

def start_charger(bid):
    s = battery_settings[bid]
    relay_pin = s["relay"]
    if s["cutoff_time"] <= 0:
        log_event(f"Battery {bid}: Time is 0, ignoring start.")
        return
    wiringpi.digitalWrite(relay_pin, wiringpi.LOW) 
    log_event(f"Battery {bid} started. Relay ON.")
    threading.Thread(target=timer_thread, args=(bid,), daemon=True).start()

def stop_charger(bid):
    relay_pin = battery_settings[bid]["relay"]
    wiringpi.digitalWrite(relay_pin, wiringpi.HIGH) 
    battery_settings[bid]["countdown"] = 0
    log_event(f"Battery {bid} stopped manually.")

def timer_thread(bid):
    s = battery_settings[bid]
    relay_pin = s["relay"]
    duration = s["cutoff_time"]
    end_time = datetime.now() + timedelta(seconds=duration)
    log_event(f"Battery {bid} Timer: Counting down {duration}s")
    time.sleep(0.5) 

    while datetime.now() < end_time:
        if wiringpi.digitalRead(relay_pin) == 1: 
            log_event(f"Battery {bid}: Relay detected OFF. Stopping timer.")
            s["countdown"] = 0
            return
        remaining = int((end_time - datetime.now()).total_seconds())
        s["countdown"] = remaining
        time.sleep(1)

    wiringpi.digitalWrite(relay_pin, wiringpi.HIGH) 
    s["countdown"] = 0
    log_event(f"Battery {bid} Timer: Finished.")

def wake_on_lan(mac):
    mac_bytes = bytes.fromhex(mac.replace(':', '').replace('-', ''))
    magic_packet = b'\xff' * 6 + mac_bytes * 16
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        s.sendto(magic_packet, ('255.255.255.255', 9))

# --- APP SETTINGS LOAD/SAVE FILTERS ---
APP_SETTINGS_FILE = os.path.join(BASE_DIR, 'config/app_settings.json')
DEFAULT_APP_SETTINGS = {
    "member_tabs": ["systemResourcesTab", "member-panel-tab"], 
    "admin_default_tab": "systemResourcesTab",
    "member_default_tab": "member-panel-tab", 
    "member_tuya_devices": [] 
}

def load_app_settings():
    if os.path.exists(APP_SETTINGS_FILE):
        try:
            with open(APP_SETTINGS_FILE, 'r') as f:
                return json.load(f)
        except Exception:
            pass
    return DEFAULT_APP_SETTINGS

def save_app_settings(settings):
    with open(APP_SETTINGS_FILE, 'w') as f:
        json.dump(settings, f, indent=4)

# ==============================================================================
# 4. FLASK ROUTINGS MODULE & WEB HANDLERS (All Dashboard Endpoints Restored)
# ==============================================================================

@app.route('/robots.txt')
def robots_txt():
    """Private dashboard: ask every crawler to stay out (X-Robots-Tag in access_control too)."""
    resp = make_response("User-agent: *\nDisallow: /\n")
    resp.mimetype = 'text/plain'
    return resp

@app.route('/')
def home():
    fan_settings = load_fan_settings()
    fan_disabled = not fan_settings["fan_enabled"]
    page = render_template('index.html', fan_settings=fan_settings, fan_disabled=fan_disabled, google_client_id=GOOGLE_CLIENT_ID, show_legacy_cloud_sync=SHOW_LEGACY_CLOUD_SYNC, disk2_installed=DISK2_INSTALLED, tts_voices=tts_engine.TTS_VOICES, tts_voice_groups=tts_engine.TTS_VOICE_GROUPS)
    resp = make_response(page_bundle.apply(page))
    # Never serve the page shell from browser cache/bfcache (Back after logout).
    resp.headers['Cache-Control'] = 'no-store'
    return resp

@app.route('/tv')
def tv_page():
    """Light, view-only page for TV browsers (remote control, no relays). Sign-in lives on /."""
    if session.get('user_role') not in ('admin', 'member'):
        return redirect('/')
    resp = make_response(render_template('tv.html'))
    resp.headers['Cache-Control'] = 'no-store'
    return resp

@app.route('/save_fan_settings', methods=['POST'])
def save_fan_settings_route():
    try:
        settings = request.get_json(silent=True)
        save_fan_settings(settings)
        return jsonify({"status": "success", "message": "Fan settings saved successfully."}), 200
    except Exception as e:
        return jsonify({"status": "error", "message": f"Error saving fan settings: {str(e)}"}), 500

@app.route('/restart', methods=['POST'])
def restart():
    try:
        def do_reboot():
            import time
            try:
                flush_solar_pending()
                _flush_jw_ram_on_exit()
                os.sync()
            except Exception:
                pass
            time.sleep(1)
            try:
                with open('/proc/sys/kernel/sysrq', 'w') as f: f.write('1\n')
                with open('/proc/sysrq-trigger', 'w') as f: f.write('b\n')
            except Exception:
                os.system('reboot -f || reboot')
        import threading
        threading.Thread(target=do_reboot, daemon=True).start()
        return jsonify({'message': 'Restarting Orange Pi...'})
    except Exception as e:
        return jsonify({'message': str(e)}), 500

@app.route('/system_resources', methods=['GET'])
def system_resources():
    try:
        resources = get_system_resources()
        return jsonify({'status': 'success', 'data': resources})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

DEVICES_FILE = os.path.join(BASE_DIR, 'tuya/devices.json')

@app.route('/load_devices', methods=['GET'])
def load_devices():
    if not os.path.exists(DEVICES_FILE):
        with open(DEVICES_FILE, 'w') as f:
            json.dump([], f)
    with open(DEVICES_FILE, 'r') as f:
        devices = json.load(f)
    return jsonify(safe_fields.without_keys(devices))

@app.route('/run_wizard', methods=['POST'])
def run_wizard():
    if session.get('user_role') != 'admin':
        return jsonify({'status': 'error', 'message': 'Access Denied: Admin authorization required'}), 403
    try:
        api_key = os.environ.get("TUYA_API_KEY")
        api_secret = os.environ.get("TUYA_API_SECRET")
        region = "us"  
        # No shell, and nothing from the wizard goes to the log or browser: its output lists the keys.
        result = subprocess.run(["python3", "-m", "tinytuya", "wizard", "-key", api_key or "", "-secret", api_secret or "",
                                 "-region", region, "-device", "scan", "-device-file", DEVICES_FILE, "-y"],
                                capture_output=True, text=True)
        if result.returncode != 0:
            return jsonify({'status': 'error', 'message': f'Wizard failed (exit code {result.returncode}).'}), 500
        return jsonify({'status': 'success', 'message': 'Wizard completed and saved to devices.json'})
    except Exception as e:
        logger.error(f"Exception running wizard: {type(e).__name__}")
        return jsonify({'status': 'error', 'message': 'Wizard could not start.'}), 500

@app.route('/send_tuya_command', methods=['POST'])
def send_tuya_command():
    data = request.get_json(silent=True) or {}
    device_id = data.get('device_id')
    dps = data.get('dps', {})
    if not device_id or not isinstance(dps, dict) or not dps:
        return jsonify({'message': 'Missing device_id or dps'}), 400
    if session.get('user_role') != 'admin' and not safe_fields.member_may_switch(load_app_settings(), device_id, dps):
        return jsonify({'message': 'This device is not assigned to your account'}), 403
    with open(DEVICES_FILE) as f:
        devices = json.load(f)
    device = next((d for d in devices if d['id'] == device_id), None)
    if not device or 'ip' not in device or 'key' not in device:
        return jsonify({'message': 'Device IP or key not found'}), 404
    dev = tinytuya.OutletDevice(device_id, device['ip'], device['key'])
    dev.set_version(float(device.get('version', 3.3)))
    for dp_str, val in dps.items():
        dev.set_status(val, int(dp_str))
    return jsonify({'message': f'Set {dps} OK'})

# Home quick controls: read-only on/off state. See quick_controls.py.
quick_controls.setup(app, DEVICES_FILE, load_app_settings)

@app.route('/command', methods=['GET', 'POST'])
def handle_command():
    try:
        data = request.get_json(silent=True) or request.values
        device_id = data.get('device_id')
        dp = int(data.get('dp'))
        state = str(data.get('state')).lower() == 'true'
        with open(DEVICES_FILE) as f:  # address and key come from our own file, never the caller
            saved = next((d for d in json.load(f) if d.get('id') == device_id), None) or {}
        local_key, device_ip = saved.get('key'), saved.get('ip')
        # A router script without a token yet must still prove it knows the key, as it always had to.
        if g.get('no_token') and not (local_key and hmac.compare_digest(
                str(data.get('local_key') or '').encode(), local_key.encode())):
            return jsonify({'status': 'error', 'message': 'Unauthorized'}), 401

        if not all([device_id, local_key, device_ip]):
            return jsonify({'status': 'error', 'message': 'Unknown device'}), 404

        # High-speed pre-check: verify device port 6668 is open on the LAN
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                sock.settimeout(0.3)  # Fast 300ms hardware ping
                if sock.connect_ex((device_ip, 6668)) != 0:
                    return jsonify({'status': 'error', 'message': f'Hardware device offline or unreachable at {device_ip}'}), 502
        except Exception as net_err:
            return jsonify({'status': 'error', 'message': f'Network check failed: {str(net_err)}'}), 502

        device = tinytuya.OutletDevice(device_id, device_ip, local_key)
        device.set_socketTimeout(0.4)  # Aggressive 400ms timeout for version mismatch drop hops

        success = False
        last_error = "Unknown communication failure"
        versions_to_try = [3.5, 3.4, 3.3, 3.1]

        for v in versions_to_try:
            try:
                device.set_version(v)
                payload = device.set_status(state, dp)
                
                if payload and 'Error' not in str(payload):
                    logger.info(f"Successfully commanded device {device_id} using protocol version {v}")
                    success = True
                    break
            except Exception as loop_err:
                last_error = str(loop_err)
                continue

        if success:
            return jsonify({'status': 'success', 'message': f'Device {device_id} set DP{dp} successfully.'}), 200
        else:
            return jsonify({'status': 'error', 'message': f'All protocol versions failed. Last error: {last_error}'}), 500

    except Exception as e:
        return jsonify({'status': 'error', 'message': f'Exception occurred: {str(e)}'}), 500

@app.route('/toggle_relay', methods=['POST'])
def relay_control():
    if session.get('user_role') != 'admin':
        return jsonify({'status': 'error', 'message': 'Unauthorized'}), 401
    try:
        data = request.form
        relay = int(data.get('relay'))
        state = data.get('state') == 'true'
        if relay not in relay_pins:
            return jsonify(success=False, error="Invalid relay number"), 400
        pin = relay_pins[relay]

        if state:
            wiringpi.digitalWrite(pin, wiringpi.LOW)
            if relay == jw_state["relay_num"]:
                jw_state.update(is_charging=True, auto_started=False, auto_hold_date="",
                                started_in_window=jw_charge.window_open(jw_state, datetime.now()))
                _save_jw_settings()
                if jw_state["mode"] == "timer" and jw_state["countdown"] <= 0:
                    jw_state["countdown"] = jw_state["timer_sec"]
                    threading.Thread(target=jw_timer_thread, daemon=True).start()
                _jw_event("JW MANUAL START (UI). Stops at target SOC / max voltage / no BMS data.")
            for bid, settings in battery_settings.items():
                if settings["relay"] == pin:
                    start_charger(bid)
                    break
        else:
            wiringpi.digitalWrite(pin, wiringpi.HIGH)
            if relay == jw_state["relay_num"]:
                _jw_mark_stopped(hold_today=True)
        return jsonify(success=True, relay=relay, state=state)
    except Exception as e:
        return jsonify(success=False, error=f"Exception: {str(e)}"), 500

@app.route('/get_cpu_temp', methods=['GET'])
def get_cpu_temp():
    try:
        cpu_temp = get_cached_cpu_temp()
        if cpu_temp is not None:
            return jsonify({"cpu_temp": cpu_temp}), 200
        return jsonify({"error": "Unable to get CPU temperature."}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/control_relay', methods=['POST'])
def control_relay():
    if session.get('user_role') != 'admin':
        return jsonify({'status': 'error', 'message': 'Access Denied: Admin authorization required'}), 403
    try:
        relay = int(request.values.get('relay'))
        turn = request.values.get('turn').lower()
        if relay not in relay_pins:
            return jsonify(success=False, error="Invalid relay number"), 400
        pin = relay_pins[relay]

        if turn == 'on':
            if relay == jw_state["relay_num"]:
                wiringpi.digitalWrite(pin, wiringpi.LOW)
                jw_state.update(is_charging=True, auto_started=False, auto_hold_date="",
                                started_in_window=jw_charge.window_open(jw_state, datetime.now()))
                _save_jw_settings()
                if jw_state["mode"] == "timer" and jw_state["countdown"] <= 0:
                    jw_state["countdown"] = jw_state["timer_sec"]
                    threading.Thread(target=jw_timer_thread, daemon=True).start()
                return jsonify(success=True, relay=relay, state="on", note="Charger ON")

            battery_found = False
            for bid, settings in battery_settings.items():
                if settings["relay"] == pin:
                    battery_found = True
                    if settings["cutoff_time"] > 0:
                        start_charger(bid)
                        return jsonify(success=True, message=f"Battery {bid} timer started.")
                    return jsonify(success=False, message=f"Battery {bid} ignored: Time is 0."), 400
            if not battery_found:
                wiringpi.digitalWrite(pin, wiringpi.LOW)
        elif turn == 'off':
            wiringpi.digitalWrite(pin, wiringpi.HIGH)
            if relay == jw_state["relay_num"]:
                _jw_mark_stopped(hold_today=True)
        else:
            return jsonify(success=False, error="Invalid turn value"), 400
        return jsonify(success=True, relay=relay, state=turn)
    except Exception as e:
        return jsonify(success=False, error=f"Exception: {str(e)}"), 500

@app.route('/relay_status', methods=['GET'])
def relay_status():
    try:
        status = {}
        for relay, pin in relay_pins.items():
            state = wiringpi.digitalRead(pin)
            status[relay] = 'ON' if state == wiringpi.LOW else 'OFF'
        return jsonify(success=True, relays=status)
    except Exception as e:
        return jsonify(success=False, error=str(e)), 500

@app.route('/battery/<int:bid>/start', methods=["POST"])
def start_battery(bid):
    if bid in battery_settings:
        start_charger(bid)
        return jsonify({"status": "started"})
    return jsonify({"error": "Invalid ID"}), 400

@app.route('/battery/<int:bid>/stop', methods=["POST"])
def stop_battery(bid):
    if bid in battery_settings:
        stop_charger(bid)
        return jsonify({"status": "stopped"})
    return jsonify({"error": "Invalid ID"}), 400

@app.route('/battery/<int:bid>/status')
def battery_status(bid):
    if bid not in battery_settings:
        return jsonify({"error": "Invalid ID"}), 400
    s = battery_settings[bid]
    is_on = (wiringpi.digitalRead(s["relay"]) == 0)
    return jsonify({
        "is_active": is_on,
        "cutoff_time": s["cutoff_time"],
        "countdown": s.get("countdown", 0)
    })

@app.route('/battery/<int:bid>/set', methods=["POST"])
def set_battery_settings(bid):
    if bid in battery_settings:
        data = request.get_json(silent=True)
        battery_settings[bid]["cutoff_time"] = int(data.get("cutoff_time", 0))
        save_battery_settings()
        return jsonify({"message": "Saved"})
    return jsonify({"error": "Invalid ID"}), 400

@app.route('/get_fan_settings', methods=['GET'])
def get_fan_settings():
    try:
        cfg = dict(load_fan_settings())
        relay_7_on = False
        try:
            pin7 = relay_pins.get(7)
            if pin7 is not None:
                relay_7_on = (wiringpi.digitalRead(pin7) == wiringpi.LOW)
        except Exception:
            pass
        cfg["relay_7_on"] = relay_7_on
        return jsonify(cfg), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/get_inv_fan_settings', methods=['GET'])
def get_inv_fan_settings():
    try:
        return jsonify(load_inv_fan_settings()), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/save_inv_fan_settings', methods=['POST'])
def save_inv_fan_settings_route():
    try:
        cfg = request.get_json(silent=True)
        save_inv_fan_settings(cfg)
        return jsonify({"status": "success", "message": "Inverter fan settings saved."}), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/inv_fan_state', methods=['GET'])
def get_inv_fan_state():
    cached = _cache_get('inv_fan_state')
    if cached is not None:
        return jsonify(cached)
    actual_on = inv_fan_is_on
    try:
        cfg = load_inv_fan_settings()
        dev_id = cfg.get("device_id")
        dp_str = str(cfg.get("dp", 1))
        if dev_id and os.path.exists(DEVICES_FILE):
            with open(DEVICES_FILE, 'r', encoding='utf-8') as f:
                devices = json.load(f)
            device = next((d for d in devices if d.get('id') == dev_id), None)
            if device and device.get('ip') and device.get('key'):
                dev = tinytuya.OutletDevice(dev_id, device['ip'], device['key'])
                dev.set_version(float(device.get('version', 3.3)))
                dev.set_socketTimeout(1.5)
                st = dev.status()
                dps = st.get('dps', {}) if isinstance(st, dict) else {}
                if dp_str in dps:
                    actual_on = bool(dps[dp_str])
    except Exception:
        pass
    payload = {
        "status": "success",
        "is_on": actual_on,
        "inv_temp": solar_live_data.get("inv_temp", "--")
    }
    return jsonify(_cache_set('inv_fan_state', payload, 10))

@app.route('/battery_settings', methods=['GET'])
def get_all_battery_settings():
    return jsonify(battery_settings)

@app.route('/battery_settings', methods=['POST'])
def update_all_battery_settings():
    try:
        data = request.get_json(silent=True)
        for bid_str, settings in data.items():
            bid = int(bid_str)
            if bid in battery_settings:
                battery_settings[bid]["cutoff_time"] = int(settings.get("cutoff_time", 0))
        save_battery_settings()
        return jsonify({"status": "success", "message": "All battery settings updated."})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/login', methods=['POST'])
def google_oauth_login():
    try:
        data = request.get_json(silent=True) or {}
        if data.get('check_session') == True:
            if session.get('user_role') in ['admin', 'member']:
                session.permanent = True  # Keep refreshing cookie expiry
                return jsonify({
                    "success": True, 
                    "role": session['user_role'], 
                    "email": session.get('user_email')
                }), 200
            else:
                return jsonify({"success": False, "message": "No valid server profile mapped"}), 401
            
        token = data.get('credential')
        if not token:
            return jsonify({"success": False, "message": "Missing authentication credentials token"}), 400

        idinfo = id_token.verify_oauth2_token(token, google_requests.Request(), GOOGLE_CLIENT_ID)
        if idinfo['iss'] not in ['accounts.google.com', 'https://accounts.google.com']:
            return jsonify({"success": False, "message": "Invalid token security issuer"}), 401

        user_email = idinfo.get('email', '').lower().strip()
        if user_email in WHITELISTED_USERS:
            assigned_role = WHITELISTED_USERS[user_email]
            session.clear()
            session['user_role'] = assigned_role
            session['user_email'] = user_email
            session['sid'] = auth_sessions.create(user_email)
            session.permanent = True
            return jsonify({
                "success": True, 
                "role": assigned_role, 
                "email": user_email
            }), 200
        return jsonify({"success": False, "message": "Email profile excluded from authorization map"}), 403
    except ValueError:
        return jsonify({"success": False, "message": "Signature verification failed"}), 401
    except Exception as e:
        logger.error(f"Login pipeline critical exception: {str(e)}")
        return jsonify({"success": False, "message": "Internal processing engine failure"}), 500

@app.route('/logout', methods=['POST'])
def backend_logout():
    # CSRF: only same-origin JS can send a JSON POST (a cross-site form cannot set
    # this content type without a CORS preflight, which is never allowed here).
    if not request.is_json:
        return jsonify({"status": "error", "message": "Bad request"}), 400
    # Revoke server-side first, so any stale copy of the cookie is useless.
    auth_sessions.revoke(session.get('sid'))
    session.clear()

    resp = make_response(jsonify({"status": "success"}))

    # Force delete the session cookie on the browser
    resp.delete_cookie(app.config.get('SESSION_COOKIE_NAME', 'session'), path='/')
    
    # Prevent caching of auth states
    resp.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    resp.headers['Pragma'] = 'no-cache'
    resp.headers['Expires'] = '0'
    
    return resp

@app.route('/api/app_settings', methods=['GET', 'POST'])
def handle_app_settings():
    if request.method == 'POST' and session.get('user_role') != 'admin':
        return jsonify({'status': 'error', 'message': 'Access Denied: Administrative role required'}), 403
    if session.get('user_role') not in ['admin', 'member']:
        return jsonify({'status': 'error', 'message': 'Access Denied: Session expired'}), 401
    if request.method == 'POST':
        try:
            new_settings = request.get_json(silent=True)
            if not isinstance(new_settings, dict):
                return jsonify({"status": "error", "message": "Invalid settings"}), 400
            save_app_settings(safe_fields.settings_without_keys(new_settings))
            return jsonify({"status": "success", "message": "Settings saved successfully."})
        except Exception as e:
            return jsonify({"status": "error", "message": str(e)}), 500
    return jsonify(safe_fields.settings_without_keys(load_app_settings()))

# --- Spotify on the Nest Hub (logic in spotify_hub.py) ---
import secrets as _secrets
import spotify_hub
import spotify_desktop
import spotify_controls
import spotify_idle
import youtube_hub
youtube_hub.start()  # keep watching a YouTube video that was playing before a restart
spotify_idle.start()  # speaker auto-on when the Hub starts playing, auto-off after idle minutes

@app.route('/api/spotify/play', methods=['POST'])
def spotify_play():
    if session.get('user_role') not in ['admin', 'member']:
        return jsonify({'ok': False, 'error': 'Session expired. Sign in again.'}), 401
    body = request.get_json(silent=True) or {}
    query = (body.get('query') or '').strip()
    title = (body.get('title') or '').strip()[:40]
    auto_shuffle = bool(body.get('shuffle'))
    if not query:
        return jsonify({'ok': False, 'error': 'Type a song, artist or playlist first.'}), 400
    if youtube_hub.is_youtube(query):
        result = youtube_hub.play(query, title=title or None)
    else:
        result = spotify_hub.play(query, title=title or None, auto_shuffle=auto_shuffle)
        if result.get('ok'):
            youtube_hub.release()
    logger.info(f"Spotify play by {session.get('user_role')}: ok={result.get('ok')}")
    if not result.get('ok'):
        logger.info(f"Spotify play failed: {result.get('error')}")
    else:
        spotify_idle.arm()
    # Always 200: Cloudflare/nginx replace 5xx bodies, which hid the real message.
    return jsonify(result), 200

@app.route('/api/spotify/commands', methods=['GET'])
def spotify_commands():
    if session.get('user_role') not in ['admin', 'member']:
        return jsonify({'ok': False, 'error': 'Session expired. Sign in again.'}), 401
    return jsonify({'ok': True, 'commands': spotify_hub.load_settings().get('quick_commands', [])}), 200

@app.route('/api/spotify/control', methods=['POST'])
def spotify_control():
    if session.get('user_role') not in ['admin', 'member']:
        return jsonify({'ok': False, 'error': 'Session expired. Sign in again.'}), 401
    body = request.get_json(silent=True) or {}
    action = (body.get('action') or '').strip()
    result = (youtube_hub.control(action, value=body.get('value'))
              or spotify_controls.control(action, value=body.get('value')))
    if not result.get('ok'):
        logger.info(f"Spotify control {action} failed: {result.get('error')}")
    elif result.get('state') != 'stopped':
        spotify_idle.arm()
    return jsonify(result), 200  # always 200, same reason as play

@app.route('/api/spotify/now', methods=['GET'])
def spotify_now():
    if session.get('user_role') not in ['admin', 'member']:
        return jsonify({'ok': False, 'error': 'Session expired. Sign in again.'}), 401
    result = youtube_hub.now() or spotify_controls.now_playing()
    if result.get('playing'):
        spotify_idle.arm()  # also catches music started from the Spotify app
    return jsonify(result), 200

@app.route('/api/spotify/settings', methods=['GET', 'POST'])
def spotify_settings():
    if session.get('user_role') != 'admin':
        return jsonify({'status': 'error', 'message': 'Admin only'}), 403
    if request.method == 'POST':
        try:
            return jsonify({'status': 'success', 'settings': spotify_hub.save_settings(request.get_json(silent=True))})
        except (ValueError, TypeError) as e:
            return jsonify({'status': 'error', 'message': f'Invalid value: {e}'}), 400
    switches = []
    try:
        with open(DEVICES_FILE) as f:
            for d in json.load(f):
                if not (d.get('ip') or '').strip():
                    continue
                for dp, info in (d.get('mapping') or {}).items():
                    if (info or {}).get('type') == 'Boolean':
                        switches.append({'id': d.get('id'), 'name': d.get('name'), 'dp': int(dp)})
    except Exception:
        logger.exception("Spotify settings: could not read Tuya devices")
    return jsonify({'status': 'success', 'settings': spotify_hub.load_settings(),
                    'connected': spotify_hub.is_connected(),
                    'wake_connected': spotify_desktop.is_connected(), 'switches': switches})

@app.route('/api/spotify/wake_login', methods=['GET'])
def spotify_wake_login():
    if session.get('user_role') != 'admin':
        return jsonify({'status': 'error', 'message': 'Admin only'}), 403
    # Sign-in secret is kept on the Pi, keyed by state (cookie sessions get overwritten by polls).
    return jsonify({'status': 'success', 'url': spotify_desktop.start_login()})

@app.route('/api/spotify/wake_connect', methods=['POST'])
def spotify_wake_connect():
    if session.get('user_role') != 'admin':
        return jsonify({'status': 'error', 'message': 'Admin only'}), 403
    try:
        spotify_desktop.finish_login((request.get_json(silent=True) or {}).get('url'))
    except spotify_desktop.DesktopAuthError as e:
        return jsonify({'status': 'error', 'message': str(e)}), 400
    return jsonify({'status': 'success', 'message': 'Hub wake-up connected.'})

@app.route('/spotify/login')
def spotify_login():
    if session.get('user_role') != 'admin':
        return redirect('/')
    try:
        return redirect(spotify_hub.start_auth())
    except spotify_hub.NotConnected as e:
        return f"Spotify setup incomplete: {e}", 500

@app.route('/spotify/callback')
def spotify_callback():
    if session.get('user_role') != 'admin':
        return redirect('/')
    if not spotify_hub.check_auth_state(request.args.get('state')) or not request.args.get('code'):
        return "Spotify sign-in failed (state mismatch or cancelled). Open Settings and try again.", 400
    try:
        spotify_hub.exchange_code(request.args['code'])
    except spotify_hub.NotConnected as e:
        return f"Spotify sign-in failed: {e}", 502
    return redirect('/')

# ==============================================================================
# 5. UNRAID CORE NODES & SYSTEM BACKUP MANAGEMENT (NAS Endpoints Restored)
# ==============================================================================

NAS_IP = os.environ.get("NAS_IP", "10.0.100.5")
NAS_USER = os.environ.get("NAS_USER", "root")
NAS_SSH_KEY = os.environ.get("NAS_SSH_KEY", "/home/orangepi/.ssh/id_rsa")
NAS_MAC = os.environ.get("NAS_MAC", "")

@app.route('/nas/control', methods=['POST'])
def nas_control():
    data = request.get_json(silent=True)
    action = data.get('action')
    cmd_map = {
        "restart_gui": '/etc/rc.d/rc.php-fpm restart && /etc/rc.d/rc.nginx restart',
        "restart_docker": '/etc/rc.d/rc.docker restart',
        "stop_array": '/usr/local/emhttp/bin/emhttp_event stop_array',
        "reboot": 'reboot',
        "shutdown": 'poweroff',
        # The UGREEN daemon rewrites the fan speed, so it stops before the fan is set to full.
        # ": opi_soft_shutdown" names the countdown so Abort can kill it. Killing only its sleep
        # would let the script carry on to poweroff.
        "soft_shutdown": "nohup bash -c ': opi_soft_shutdown ; /etc/rc.d/rc.docker stop ; /usr/local/emhttp/bin/emhttp_event stop_array ; sleep 10 ; /usr/local/emhttp/plugins/ugreen-nas-control/backend/ugreen-nas-ctl stop ; for d in /sys/class/hwmon/hwmon*; do if [ -f \"$d/pwm3_enable\" ]; then echo 1 > \"$d/pwm3_enable\"; echo 255 > \"$d/pwm3\"; fi; done ; sleep 2400 && poweroff' > /dev/null 2>&1 &",
        "cancel_shutdown": "pkill -f '[o]pi_soft_shutdown' ; /usr/local/emhttp/plugins/ugreen-nas-control/backend/ugreen-nas-ctl start >/dev/null 2>&1 ; /usr/local/emhttp/bin/emhttp_event start_array ; /etc/rc.d/rc.docker start"
    }
    try:
        if action == "wake":
            wake_on_lan(NAS_MAC)
            return jsonify({"status": "success", "message": "Magic Packet Sent to NAS"})
        if action in cmd_map:
            remote_cmd = cmd_map[action]
            ssh = ["ssh", "-o", "StrictHostKeyChecking=no", "-o", "ConnectTimeout=5", "-i", NAS_SSH_KEY, f"{NAS_USER}@{NAS_IP}", remote_cmd]
            subprocess.Popen(ssh) 
            return jsonify({"status": "success", "message": f"Command '{action}' sent to NAS"})
        return jsonify({"status": "error", "message": "Invalid Action"}), 400
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/nas/overview')
def nas_overview_route():
    cached = _cache_get('nas_overview')
    if cached is None:
        cached = _cache_set('nas_overview', nas_overview.overview(), 8)
    return jsonify(cached)

@app.route('/nas_status')
def nas_status():
    cached = _cache_get('nas_status')
    if cached is not None:
        return jsonify(cached), 200
    response = os.system("ping -c 1 -W 1 10.0.100.5 > /dev/null 2>&1")
    payload = _cache_set('nas_status', {"status": "online" if response == 0 else "offline"}, 10)
    return jsonify(payload), 200

# Disk 2 (/dev/sdc) was removed after the drive failure. False greys out its card, skips its
# status check and refuses wake requests for it. Set True when a replacement disk is installed.
DISK2_INSTALLED = False

@app.route('/nas/disk_status', methods=['GET'])
def nas_disk_status():
    cached = _cache_get('nas_disk_status')
    if cached is not None:
        return jsonify(cached)
    status = {"1": "unknown", "2": "unknown" if DISK2_INSTALLED else "absent"}
    # Single SSH command queries both drives simultaneously
    disks = "/dev/sdb /dev/sdc" if DISK2_INSTALLED else "/dev/sdb"
    cmd = ["ssh", "-o", "StrictHostKeyChecking=no", "-o", "ConnectTimeout=3", "-i", NAS_SSH_KEY, f"{NAS_USER}@{NAS_IP}", f"hdparm -C {disks}"]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
        out = result.stdout.lower()
        
        # Parse sdb
        if "/dev/sdb:" in out:
            sdb_section = out.split("/dev/sdb:")[1].split("/dev/sdc:")[0]
            if "active" in sdb_section or "idle" in sdb_section:
                status["1"] = "active"
            elif "standby" in sdb_section or "sleep" in sdb_section:
                status["1"] = "standby"
                
        # Parse sdc
        if DISK2_INSTALLED and "/dev/sdc:" in out:
            sdc_section = out.split("/dev/sdc:")[1]
            if "active" in sdc_section or "idle" in sdc_section:
                status["2"] = "active"
            elif "standby" in sdc_section or "sleep" in sdc_section:
                status["2"] = "standby"
    except Exception as e:
        logger.error(f"[NAS DISK] SSH status check error: {e}")
    return jsonify(_cache_set('nas_disk_status', {"status": "success", "data": status}, 30))

@app.route('/nas/wake_disk', methods=['POST'])
def nas_wake_disk():
    data = request.get_json(silent=True) or {}
    target = data.get('target')
    if target == '2' and not DISK2_INSTALLED:
        return jsonify({"status": "error", "message": "Disk 2 is not installed"})
    commands = []
    if target in ['1', 'both']:
        commands.append("dd if=/dev/sdb count=1 of=/dev/null 2>/dev/null")
    if target in ['2', 'both'] and DISK2_INSTALLED:
        commands.append("dd if=/dev/sdc count=1 of=/dev/null 2>/dev/null")
    if not commands:
        return jsonify({"status": "error", "message": "Invalid target"})
    remote_cmd = " ; ".join(commands)
    cmd = f"ssh -o StrictHostKeyChecking=no -i {NAS_SSH_KEY} {NAS_USER}@{NAS_IP} '{remote_cmd}'"
    try:
        subprocess.Popen(cmd, shell=True) 
        return jsonify({"status": "success", "message": "Wake command sent"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})

@app.route('/nas/work_mode', methods=['POST'])
def nas_work_mode():
    data = request.get_json(silent=True)
    enable_work = data.get('state', False)
    if enable_work:
        remote_cmd = (
            "echo performance > /sys/module/pcie_aspm/parameters/policy ; "
            "echo performance | tee /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor > /dev/null ; "
            "docker ps -a -q | xargs --no-run-if-empty -I {} docker update --cpuset-cpus '1,2,3' {} ; "
            "kill $(cat /tmp/nas_awake.pid 2>/dev/null) 2>/dev/null ; "
            "nohup bash -c 'echo $$ > /tmp/nas_awake.pid; while true; do dd if=/dev/sdb count=1 of=/dev/null 2>/dev/null; dd if=/dev/sdc count=1 of=/dev/null 2>/dev/null; sleep 1800; done' >/dev/null 2>&1 &"
        )
        msg = "WORK MODE ON: SMB Prioritized, Disks Locked Awake."
    else:
        remote_cmd = (
            "echo powersave > /sys/module/pcie_aspm/parameters/policy ; "
            "echo powersave | tee /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor > /dev/null ; "
            "docker ps -a -q | xargs --no-run-if-empty -I {} docker update --cpuset-cpus '0,1,2,3' {} ; "
            "kill $(cat /tmp/nas_awake.pid 2>/dev/null) 2>/dev/null ; rm -f /tmp/nas_awake.pid"
        )
        msg = "ECO MODE ON: Power saving active, Unraid Spindown Timer Restored."
    ssh_cmd = ["ssh", "-o", "StrictHostKeyChecking=no", "-i", NAS_SSH_KEY, f"{NAS_USER}@{NAS_IP}", remote_cmd]
    try:
        subprocess.run(ssh_cmd, check=True, capture_output=True)
        set_nas_work_mode(enable_work)
        return jsonify({"status": "success", "message": msg})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/nas/work_mode/status', methods=['GET'])
def nas_work_mode_status():
    return jsonify({"status": "success", "state": get_nas_work_mode()})

TUYA_GUI_FILE = os.path.join(BASE_DIR, 'tuya/tuya_gui_devices.json')

@app.route('/get_tuya_gui_devices', methods=['GET'])
def get_tuya_gui_devices():
    try:
        with open(TUYA_GUI_FILE) as f: data = json.load(f)
    except FileNotFoundError: data = []
    return jsonify(safe_fields.without_keys(data))

@app.route('/save_tuya_gui_devices', methods=['POST'])
def save_tuya_gui_devices():
    devices = request.get_json(silent=True)
    if not isinstance(devices, list):
        return jsonify({"success": False, "message": "Expected a list of devices"}), 400
    try:
        with open(TUYA_GUI_FILE) as f: saved = json.load(f)
    except (OSError, ValueError): saved = []
    with open(TUYA_GUI_FILE, 'w') as f: json.dump(safe_fields.with_saved_keys(devices, saved), f, indent=4)
    return jsonify({"success": True})

# ==============================================================================
# 6. MIKROTIK CORE CONTROLLERS & DHCP BRIDGES (Networking Paths Restored)
# ==============================================================================

@app.route("/mikrotik_scripts", methods=["GET"])
def mikrotik_scripts():
    target = request.args.get("target", "home")
    api = None
    try:
        api = get_api(target)
        raw_scripts = list(api('/system/script/print'))
        priority_scripts = []
        other_scripts = []
        exclude_keywords = ["Sales", "TotalSales", "exclude"]
        
        for s in raw_scripts:
            name = s.get('name', 'Unknown')
            source = s.get('source', '')
            comment = s.get('comment', '') or ''
            
            if any(keyword in comment for keyword in exclude_keywords):
                continue
                
            script_data = {"name": name, "source": source, "comment": comment}
            
            match = re.search(r'Script[_\s-]?(\d+)', comment, re.IGNORECASE)
            if match:
                script_data["rank"] = int(match.group(1))
                priority_scripts.append(script_data)
            else:
                other_scripts.append(script_data)

        priority_scripts.sort(key=lambda x: (x["rank"], x["name"].lower()))
        other_scripts.sort(key=lambda x: x["name"].lower())

        return jsonify({
            "status": "success",
            "target": target,
            "priority_scripts": priority_scripts,
            "other_scripts": other_scripts
        })
    except Exception as e:
        logger.error(f"MikroTik [{target}] Script Error: {e}") 
        return jsonify({"status": "error", "message": str(e)}), 500
    finally:
        if api:
            try: api.close()
            except Exception: pass

@app.route("/mikrotik_run_script", methods=["POST"])
def mikrotik_run_script():
    if session.get('user_role') != 'admin': return jsonify({'status': 'error', 'message': 'Unauthorized'}), 401
    try:
        data = request.get_json(silent=True) or {}
        script_name = data.get("name")
        target = data.get("target", "home")
        target_ip = MT_ROUTERS.get(target)
        if not target_ip: return jsonify({"status": "error", "message": "Unknown router"}), 400

        if not script_name: return jsonify({"status": "error", "message": "No script name provided"}), 400
        
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        try:
            client.connect(target_ip, username=MT_USER, password=MT_PASS, timeout=10, key_filename=(MT_SSH_KEY if os.path.exists(MT_SSH_KEY) else None))
            command = f'/system script run "{script_name}"'
            _, _, stderr = client.exec_command(command)
            error = stderr.read().decode().strip()
            client.close()
            if error: return jsonify({"status": "error", "message": f"Router Error: {error}"})
            return jsonify({"status": "success", "message": f"Script '{script_name}' executed on {target.upper()}."})
        except Exception as ssh_err: return jsonify({"status": "error", "message": f"SSH Connection Failed: {str(ssh_err)}"}), 500
    except Exception as e: return jsonify({"status": "error", "message": str(e)}), 500

# MikroTik Hotspot Profile Pairing Map: {profile: opposite_profile}
HOTSPOT_PROFILE_MAP = {
    "home_bypassed": "home_bypassed_non_heavy",
    "home_bypassed_non_heavy": "home_bypassed",
    "RM_Profile": "RM_Profile_heavy",
    "RM_Profile_heavy": "RM_Profile",
    "RM_Profile_PC": "RM_Profile_PC_non_heavy",
    "RM_Profile_PC_non_heavy": "RM_Profile_PC"
}

# Set of profiles considered "stable"
HOTSPOT_STABLE_PROFILES = {
    "home_bypassed_non_heavy",
    "RM_Profile",
    "RM_Profile_PC_non_heavy"
}

def get_hotspot_user_for_client(client_ip):
    client_ip = str(ipaddress.ip_address(client_ip))
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        client.connect(MT_HOST, username=MT_USER, password=MT_PASS, timeout=5, key_filename=(MT_SSH_KEY if os.path.exists(MT_SSH_KEY) else None))
        # NOTE: The hotspot host table tracks two address fields per client:
        #   - "address"    : the client's original DHCP-leased IP.
        #   - "to-address" : the address the HotSpot may translate/reassign the
        #                    client to internally (can differ from "address").
        # request.remote_addr (client_ip) usually matches "address" for LAN-local
        # requests, but can match "to-address" instead whenever the HotSpot has
        # translated the client onto a different address. Match against EITHER
        # field so the lookup keeps working in both scenarios instead of relying
        # solely on the original DHCP-leased "address".
        _, stdout, stderr = client.exec_command(
            f'/ip hotspot host print detail where (address="{client_ip}" or to-address="{client_ip}")'
        )
        host_output = stdout.read().decode().strip()
        host_error = stderr.read().decode().strip()
        if host_error:
            raise RuntimeError(host_error)

        mac_match = re.search(r"mac-address=([0-9A-Fa-f:]{17})", host_output)
        if not mac_match:
            raise LookupError("This device was not found in the MikroTik hotspot host list.")
        mac_address = mac_match.group(1)
        mac_upper = mac_address.upper()
        mac_lower = mac_address.lower()

        # Try matching by name (upper, lower, or mac-address attribute)
        cmd = f'/ip hotspot user print detail where name="{mac_upper}" or name="{mac_lower}" or mac-address="{mac_upper}" or mac-address="{mac_lower}"'
        _, stdout, stderr = client.exec_command(cmd)
        user_output = stdout.read().decode().strip()
        user_error = stderr.read().decode().strip()
        if user_error:
            raise RuntimeError(user_error)

        profile_match = re.search(r"(?:^|\s)profile=([^\s]+)", user_output)
        if not profile_match:
            # Fallback to checking active sessions if user table entry is dynamic/voucher
            _, stdout_act, _ = client.exec_command(
                f'/ip hotspot active print detail where mac-address="{mac_upper}" or mac-address="{mac_lower}"'
            )
            act_output = stdout_act.read().decode().strip()
            profile_match = re.search(r"(?:^|\s)profile=([^\s]+)", act_output)

        if not profile_match:
            raise LookupError(f"No hotspot user matching MAC {mac_address} (IP: {client_ip}) was found.")
        return client, mac_address, profile_match.group(1)
    except Exception:
        client.close()
        raise

def is_pldt_active():
    """Returns True if PLDT is the currently active/online ISP."""
    try:
        if os.path.exists(ISP_FILE):
            with open(ISP_FILE, 'r') as f:
                st = json.load(f)
            return st.get("PLDT") == "online"
    except Exception as e:
        logger.error(f"[ISP CHECK] Error reading {ISP_FILE}: {e}")
    return False


# In-memory map of authenticated session/user to local LAN IP
CLIENT_LAN_IP_MAP = {}

@app.route('/api/stamp_lan_ip', methods=['POST'])
def api_stamp_lan_ip():
    # Only accept private LAN addresses
    real_ip = request.remote_addr
    if real_ip and (real_ip.startswith("10.") or real_ip.startswith("192.168.") or real_ip.startswith("172.")):
        session_id = session.get('user_id') or session.get('email') or request.cookies.get('session')
        if session_id:
            CLIENT_LAN_IP_MAP[session_id] = real_ip
        session['local_lan_ip'] = real_ip
        return jsonify({'status': 'success', 'lan_ip': real_ip})
    return jsonify({'status': 'ignored', 'remote_addr': real_ip}), 400

@app.route('/api/hotspot/profile', methods=['GET', 'POST'])
def hotspot_profile():
    if session.get('user_role') not in ['admin', 'member']:
        return jsonify({'status': 'error', 'message': 'Authentication required'}), 401

    user_email = session.get('email') or session.get('user_email')
    if not user_email:
        return jsonify({'status': 'error', 'message': 'No Google account associated with current session'}), 400

    devices_file = os.path.join(os.path.dirname(__file__), 'config', 'user_devices.json')
    user_macs = []
    if os.path.exists(devices_file):
        try:
            with open(devices_file, 'r') as df:
                mappings = json.load(df)
                user_macs = mappings.get(user_email, [])
        except Exception as e:
            logger.error(f'[HOTSPOT] Error reading {devices_file}: {e}')

    if not user_macs:
        return jsonify({
            'status': 'error',
            'message': f'No devices registered for {user_email}. Add them to user_devices.json.'
        }), 404

    pldt_online = is_pldt_active()
    if request.method == 'POST' and pldt_online:
        return jsonify({
            'status': 'error',
            'message': 'Profile switching is disabled while PLDT is active.'
        }), 403

    cache_key = f'hotspot_profile:{user_email}'
    if request.method == 'GET':
        cached = _cache_get(cache_key)
        if cached is not None:
            return jsonify(cached)
    else:
        _cache_invalidate(cache_key)

    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        client.connect(MT_HOST, username=MT_USER, password=MT_PASS, timeout=5, key_filename=(MT_SSH_KEY if os.path.exists(MT_SSH_KEY) else None))

        device_profiles = {}
        for mac in user_macs:
            m_u = mac.upper()
            m_l = mac.lower()
            cmd = f'/ip hotspot user print detail where name="{m_u}" or name="{m_l}"'
            _, stdout, _ = client.exec_command(cmd)
            user_out = stdout.read().decode().strip()
            prof_match = re.search(r'(?:^|\s)profile=([^\s]+)', user_out)
            if not prof_match:
                cmd_act = f'/ip hotspot active print detail where mac-address="{m_u}" or mac-address="{m_l}"'
                _, stdout_act, _ = client.exec_command(cmd_act)
                prof_match = re.search(r'(?:^|\s)profile=([^\s]+)', stdout_act.read().decode().strip())
            if prof_match:
                device_profiles[mac] = prof_match.group(1)

        if not device_profiles:
            return jsonify({
                'status': 'error',
                'message': 'None of your registered devices were found on MikroTik hotspot.'
            }), 404

        first_mac = user_macs[0]
        current_profile = device_profiles.get(first_mac, list(device_profiles.values())[0])

        if request.method == 'POST':
            batch = []
            updated_profiles = {}
            for mac, cur_p in device_profiles.items():
                target = HOTSPOT_PROFILE_MAP.get(cur_p)
                if not target:
                    logger.warning(f'[HOTSPOT] No paired profile mapped for {cur_p} on {mac}')
                    continue
                m_u = mac.upper()
                m_l = mac.lower()
                batch.append(f'/ip hotspot user set [find name="{m_u}" or name="{m_l}"] profile={target}')
                batch.append(f'/ip hotspot host remove [find where mac-address="{m_u}" or mac-address="{m_l}"]')
                updated_profiles[mac] = target

            if batch:
                _, stdout, stderr = client.exec_command('; '.join(batch))
                stdout.read()
                err = stderr.read().decode().strip()
                if err:
                    logger.warning(f'[HOTSPOT] MikroTik batch warning: {err}')
                device_profiles = updated_profiles
                current_profile = device_profiles.get(first_mac, list(device_profiles.values())[0])

        payload = {
            'status': 'success',
            'profile': current_profile,
            'stable': current_profile in HOTSPOT_STABLE_PROFILES,
            'device_count': len(user_macs),
            'email': user_email,
            'enabled': not pldt_online,
            'pldt_active': pldt_online
        }
        return jsonify(_cache_set(cache_key, payload, 20))
    except Exception as e:
        logger.error(f'[HOTSPOT] MikroTik operation error: {e}')
        return jsonify({'status': 'error', 'message': f'MikroTik error: {str(e)}'}), 502
    finally:
        client.close()

@app.route("/mikrotik_info", methods=["GET"])
def mikrotik_info():
    target = "redtop" if request.args.get("target") == "redtop" else "home"
    cache_key = f"mikrotik_info:{target}"
    cached = _cache_get(cache_key)
    if cached is not None:
        return jsonify(cached)
    api = None
    try:
        api = get_api(target)
        payload = {"status": "success", "target": target, **mikrotik_overview.overview(api)}
        return jsonify(_cache_set(cache_key, payload, 30))
    except Exception as e:
        logger.error(f"MikroTik [{target}] Info Error: {e}")
        return jsonify({"status": "error", "target": target, "message": str(e)})
    finally:
        if api:
            try: api.close()
            except Exception: pass

ruijie_seen_store = ruijie_seen.Seen(os.path.join(BASE_DIR, "data/ruijie_seen.json"))
ruijie_control = ruijie_actions.Actions(ruijie_wifi.client, os.path.join(BASE_DIR, "data/ruijie_release.json"))


def _ruijie_view():
    """Access points and users, at most one router read every 20 seconds."""
    cached = _cache_get("ruijie_overview")
    if cached is None:
        cached = _cache_set("ruijie_overview", ruijie_seen_store.update(ruijie_wifi.client.overview()), 20)
    return cached

@app.route("/ruijie/overview", methods=["GET"])
def ruijie_overview():
    """Ruijie access points and connected users (admin)."""
    try:
        view = {"status": "success", **_ruijie_view()}
    except ruijie_wifi.RuijieError as e:
        logger.warning(f"[RUIJIE] {e}")
        view = {"status": "error", "code": e.code, "message": str(e)}
    return jsonify({**view, **ruijie_control.status()})

@app.route("/ruijie/action", methods=["POST"])
def ruijie_action():
    """Reconnect one Wi-Fi device or restart one access point (admin)."""
    data = request.get_json(silent=True) or {}
    try:
        if data.get("action") == "reconnect":
            result = ruijie_control.reconnect(data.get("mac"))
        elif data.get("action") == "restart":
            result = ruijie_control.restart(data.get("sn"))
        else:
            return jsonify({"status": "error", "message": "Unknown action"}), 400
        return jsonify({"status": "success", **result})
    except ruijie_wifi.RuijieError as e:
        logger.warning(f"[RUIJIE] {e}")
        return jsonify({"status": "error", "code": e.code, "message": str(e)})
    finally:
        with _TTL_CACHE_LOCK:
            _TTL_CACHE.pop("ruijie_overview", None)

@app.route("/mikrotik_command", methods=["POST"])
def mikrotik_command():
    if session.get('user_role') != 'admin': return jsonify({'status': 'error', 'message': 'Unauthorized'}), 401
    try:
        data = request.get_json(silent=True) or {}
        raw_command = data.get("command", "").strip()
        target = data.get("target", "home")
        target_ip = MT_ROUTERS.get(target, MT_ROUTERS["home"])

        if not raw_command: return jsonify({"status": "error", "message": "No command provided"}), 400
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        try:
            client.connect(target_ip, username=MT_USER, password=MT_PASS, timeout=5, key_filename=(MT_SSH_KEY if os.path.exists(MT_SSH_KEY) else None))
            _, stdout, stderr = client.exec_command(raw_command)
            output = stdout.read().decode().strip()
            error = stderr.read().decode().strip()
            client.close()
            full_output = output
            if error: full_output += f"\n[Stderr]: {error}"
            return jsonify({"status": "success", "response": full_output or "Done (No output returned)"})
        except Exception as ssh_err: return jsonify({"status": "error", "message": f"SSH Connection Failed: {str(ssh_err)}"}), 500
    except Exception as e: return jsonify({"status": "error", "message": str(e)}), 500


# --- Router Backups SFTP Manager ---
BACKUP_DIR = os.path.join(BASE_DIR, 'mikrotik')

@app.route('/mikrotik_backups', methods=['GET'])
def list_backups():
    if not os.path.exists(BACKUP_DIR): return jsonify({"status": "error", "message": "Backup directory not found"})
    files = []
    try:
        for f in os.listdir(BACKUP_DIR):
            full_path = os.path.join(BACKUP_DIR, f)
            if os.path.isfile(full_path):
                files.append({"name": f, "size": f"{round(os.path.getsize(full_path) / 1024, 2)} KB", "date": datetime.fromtimestamp(os.path.getmtime(full_path)).strftime('%Y-%m-%d %H:%M:%S'), "timestamp": os.path.getmtime(full_path)})
        files.sort(key=lambda x: x['timestamp'], reverse=True)
        return jsonify({"status": "success", "files": files})
    except Exception as e: return jsonify({"status": "error", "message": str(e)})

@app.route('/download_backup/<path:filename>')
def download_backup(filename):
    return send_from_directory(BACKUP_DIR, filename, as_attachment=True)

@app.route('/upload_backup_to_mt', methods=['POST'])
def upload_backup_to_mt():
    """Copies a backup file onto the chosen router. It does not restore it."""
    data = request.get_json(silent=True) or {}
    filename, target = data.get('filename'), data.get('target')
    target_ip = MT_ROUTERS.get(target) if isinstance(target, str) else None
    if not target_ip: return jsonify({"status": "error", "message": "Unknown router"}), 400
    local_path = safe_fields.file_inside(BACKUP_DIR, filename)
    if not local_path: return jsonify({"status": "error", "message": "File local mismatch"})
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        ssh.connect(target_ip, username=MT_USER, password=MT_PASS, timeout=10, key_filename=(MT_SSH_KEY if os.path.exists(MT_SSH_KEY) else None))
        sftp = ssh.open_sftp()
        sftp.put(local_path, f"/{filename}")
        return jsonify({"status": "success", "message": f"Uploaded {filename} to the {target.title()} router."})
    except Exception as e:
        logger.error(f"[MIKROTIK] Upload to {target} failed: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500
    finally:
        ssh.close()

# --- RCLONE SYNC SYSTEM WORKERS (legacy) ---
# The two-way rclone bisync (OneDrive/Google Drive/Dropbox <-> /mnt/risk_backup) was retired
# after the NAS drive failure. False hides the Backups tab, makes /rclone_status return 404 and
# blocks the Sync_*/Resync_*/1_Sync_*/OneDrive_weekly_bisync User Scripts. True restores it all.
SHOW_LEGACY_CLOUD_SYNC = False
LEGACY_SYNC_SCRIPT_RE = re.compile(r'^(Sync_|Resync_|1_Sync_)|OneDrive_weekly_bisync', re.IGNORECASE)

def _legacy_sync_blocked(script_name):
    return not SHOW_LEGACY_CLOUD_SYNC and bool(LEGACY_SYNC_SCRIPT_RE.search(script_name or ''))

# /mnt/risk_backup (failed drive) is now an empty folder in the NAS's RAM. Scripts that use it
# would fill RAM, or worse: `rclone sync`/`bisync --force` from an empty folder deletes cloud files.
# While it is not a real mount, every User Script whose text mentions it (or bisync, or calls the
# old 1_Sync_* scripts, like Master_Cloud_Sync) is hidden and refused. Checked live on the NAS.
LEGACY_MOUNT = '/mnt/risk_backup'
UNRAID_SCRIPTS_DIR = '/boot/config/plugins/user.scripts/scripts'

def _scripts_needing_missing_mount():
    """Set of NAS User Script names unsafe to run now, or None if the NAS can't be checked."""
    cached = _cache_get('unsafe_unraid_scripts')
    if cached is not None:
        return cached
    remote = (f"mountpoint -q {LEGACY_MOUNT} && exit 0; cd {UNRAID_SCRIPTS_DIR} && "
              "grep -l -E 'risk_backup|bisync|1_Sync_|Sync_(Dropbox|GoogleDrive|OneDrive)' */script 2>/dev/null; exit 0")
    try:
        r = subprocess.run(["ssh", "-o", "StrictHostKeyChecking=no", "-o", "ConnectTimeout=5", "-i", NAS_SSH_KEY,
                            f"{NAS_USER}@{NAS_IP}", remote], capture_output=True, text=True, timeout=10)
    except Exception:
        return None
    if r.returncode != 0:
        return None
    names = frozenset(line[:-len('/script')] for line in r.stdout.splitlines() if line.endswith('/script'))
    return _cache_set('unsafe_unraid_scripts', names, 60)

REMOTE_LOG_PATHS = {
    "Dropbox": "/mnt/cache_drive/appdata/rclone/logs/dropbox.log",
    "OneDrive": "/mnt/cache_drive/appdata/rclone/logs/onedrive.log",
    "Google Drive": "/mnt/cache_drive/appdata/rclone/logs/gdrive.log"
}

def check_sync_log(service_name, remote_path):
    status = {"service": service_name, "is_running": False, "last_message": "Connecting...", "status_text": "Offline", "status_color": "text-gray-500", "last_update": "N/A"}
    try:
        check_proc = subprocess.run(["ssh", "-o", "StrictHostKeyChecking=no", "-i", "/home/orangepi/.ssh/id_rsa", "root@10.0.100.5", f"pgrep -f 'rclone.*{service_name}'"], capture_output=True, timeout=5)
        if check_proc.returncode == 0:
            status["is_running"] = True
            status["status_text"] = "Syncing..."
            status["status_color"] = "text-blue-400 animate-pulse"
        cmd = f"stat -c '%y' '{remote_path}' && echo '---SPLIT---' && tail -n 200 '{remote_path}'"
        result = subprocess.run(["ssh", "-o", "StrictHostKeyChecking=no", "-i", "/home/orangepi/.ssh/id_rsa", "root@10.0.100.5", cmd], capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            parts = result.stdout.split('---SPLIT---')
            status["last_update"] = parts[0].strip()[:19]
            log_content = parts[1].strip() if len(parts) > 1 else "Log empty"
            status["last_message"] = log_content
            if not status["is_running"]:
                if "Bisync successful" in log_content: status["status_text"], status["status_color"] = "Success", "text-green-500"
                elif any(err in log_content for err in ["aborted", "Error", "Failed"]): status["status_text"], status["status_color"] = "Error", "text-red-500"
                else: status["status_text"], status["status_color"] = "Idle", "text-gray-400"
        else: status["last_message"] = "Log missing on server"
    except Exception as e: status["last_message"] = f"SSH Error: {e}"
    return status

@app.route('/rclone_status')
def get_rclone_status():
    if not SHOW_LEGACY_CLOUD_SYNC:
        return jsonify({"status": "disabled", "message": "Legacy cloud sync is disabled"}), 404
    cached = _cache_get('rclone_status')
    if cached is not None:
        return jsonify(cached)
    results = []
    for name, path in REMOTE_LOG_PATHS.items(): results.append(check_sync_log(name, path))
    return jsonify(_cache_set('rclone_status', {"status": "success", "data": results}, 15))
    
# --- ONEDRIVE BACKUP UPLOAD CARD (NAS tab; logic in nas_backup_status.py) ---
@app.route('/nas/onedrive_backup/status')
def nas_onedrive_backup_status():
    if session.get('user_role') != 'admin': return jsonify({'status': 'error', 'message': 'Unauthorized'}), 401
    upload = _cache_get('onedrive_backup_status')
    if upload is None:
        upload = _cache_set('onedrive_backup_status', nas_backup_status.upload_status(), 60)
    sizes = _cache_get('onedrive_backup_sizes')
    if sizes is None and upload['reachable']:
        sizes = nas_backup_status.backup_sizes()
        if sizes is not None:
            _cache_set('onedrive_backup_sizes', sizes, 600)  # du is slow on the array; refresh every 10 min
    return jsonify({**upload, "sizes": sizes, "opi_push": nas_backup_status.opi_push_status()})

@app.route('/nas/onedrive_backup/log')
def nas_onedrive_backup_log():
    if session.get('user_role') != 'admin': return jsonify({'status': 'error', 'message': 'Unauthorized'}), 401
    log = _cache_get('onedrive_backup_log')
    if log is None:
        log = nas_backup_status.upload_log(60)
        if log is None:
            return jsonify({"status": "unreachable", "message": "NAS unreachable"}), 503
        _cache_set('onedrive_backup_log', log, 60)
    return jsonify({"status": "success", "log": log})

@app.route('/nas/onedrive_backup/run', methods=['POST'])
def nas_onedrive_backup_run():
    if session.get('user_role') != 'admin': return jsonify({'status': 'error', 'message': 'Unauthorized'}), 401
    ok, message = nas_backup_status.run_upload_now()  # re-reads the status file, refuses while running
    _cache_invalidate('onedrive_backup_status', 'onedrive_backup_log')
    return jsonify({"status": "success" if ok else "error", "message": message}), (200 if ok else 409)

# --- MIKROTIK USER SCRIPT INTERFACES ---
@app.route('/unraid/scripts', methods=['GET'])
def list_unraid_scripts():
    if session.get('user_role') != 'admin': return jsonify({'status': 'error', 'message': 'Unauthorized'}), 401
    cmd = ["ssh", "-o", "StrictHostKeyChecking=no", "-i", "/home/orangepi/.ssh/id_rsa", "root@10.0.100.5", "ls -1 /boot/config/plugins/user.scripts/scripts"]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            scripts = [s.strip() for s in result.stdout.split('\n') if s.strip()]
            unsafe = _scripts_needing_missing_mount()
            if unsafe is None:
                return jsonify({"status": "error", "message": "Could not check which scripts are safe to run"})
            hidden = [s for s in scripts if _legacy_sync_blocked(s) or s in unsafe]
            return jsonify({"status": "success", "scripts": [s for s in scripts if s not in hidden], "hidden": hidden})
        return jsonify({"status": "error", "message": result.stderr.strip()})
    except Exception as e: return jsonify({"status": "error", "message": str(e)})

@app.route('/unraid/run_script', methods=['POST'])
def run_unraid_script():
    if session.get('user_role') != 'admin': return jsonify({'status': 'error', 'message': 'Unauthorized'}), 401
    try:
        script_name = request.json.get('script_name')
        if not script_name: return jsonify({"status": "error", "message": "Missing variable script name"})
        if '/' in script_name or script_name.startswith('.'):
            return jsonify({"status": "error", "message": "Invalid script name"}), 400
        if _legacy_sync_blocked(script_name):
            return jsonify({"status": "error", "message": f"{script_name} is disabled (legacy cloud sync retired)"}), 403
        unsafe = _scripts_needing_missing_mount()
        if unsafe is None:
            return jsonify({"status": "error", "message": "Could not check the NAS, so nothing was started"}), 503
        if script_name in unsafe:
            return jsonify({"status": "error", "message": f"{script_name} uses {LEGACY_MOUNT}, which is not mounted. Not started."}), 403
        script_path = shlex.quote(f"{UNRAID_SCRIPTS_DIR}/{script_name}/script")
        subprocess.Popen(["ssh", "-o", "StrictHostKeyChecking=no", "-i", "/home/orangepi/.ssh/id_rsa", "root@10.0.100.5", f"nohup bash {script_path} > /dev/null 2>&1 &"])
        return jsonify({"status": "success", "message": f"Started {script_name}"})
    except Exception as e: return jsonify({"status": "error", "message": str(e)})

@app.route('/restart_flask', methods=['POST'])
def restart_flask():
    try:
        def do_exit():
            import time
            try:
                flush_solar_pending()
                _flush_jw_ram_on_exit()
                os.sync()
            except Exception:
                pass
            time.sleep(1)
            os._exit(0)
        import threading
        threading.Thread(target=do_exit, daemon=True).start()
        return jsonify({'status': 'success', 'message': 'Restarting Flask server...'})
    except Exception as e: return jsonify({'status': 'error', 'message': str(e)}), 500

# ==============================================================================
# 7. INDEPENDENT SOLIS/GOODWE SOLAR ENGINE & JAMES WATT (All Graphs Restored)
# ==============================================================================

JW_SETTINGS_FILE = os.path.join(BASE_DIR, 'solar/james_watt_settings.json')
JW_LOG_FILE = os.path.join(BASE_DIR, 'solar/james_watt_history.csv')

# Separate state object
jw_state = {
    "mode": "timer",        
    "target_v": 28.5,       
    "target_soc": 85,       
    "timer_sec": 3600,      
    "countdown": 0,         
    "relay_num": 5,         
    "bms_mac": os.environ.get("BMS_MAC", ""),
    "thread_running": False,
    "auto_charge_enabled": False,
    "auto_charge_soc": 50,
    "auto_charge_start": "09:00",
    "auto_charge_end": "15:00",
    "is_charging": False,
    "voltage_cutoff_date": "",
    "discharge_switch": "",
    "discharge_target_soc": 50,
    "is_discharging": False,
    "auto_hold_date": "",    # auto-charge paused for this date (manual stop / timer done)
    "auto_started": False    # current charge was started by auto-charge
}

# Settings the UI may change, and everything written to JW_SETTINGS_FILE
JW_CONFIG_KEYS = ["mode", "target_v", "target_soc", "timer_sec", "bms_mac", "auto_charge_enabled",
                  "auto_charge_soc", "auto_charge_start", "auto_charge_end",
                  "discharge_switch", "discharge_target_soc"]
JW_PERSIST_KEYS = JW_CONFIG_KEYS + ["relay_num", "is_charging", "voltage_cutoff_date", "is_discharging",
                                    "auto_hold_date", "auto_started"]

def _save_jw_settings():
    """Atomic write (temp file + rename) so a restart mid-write can't corrupt the settings."""
    tmp = JW_SETTINGS_FILE + ".tmp"
    try:
        with open(tmp, 'w') as f:
            json.dump({k: jw_state[k] for k in JW_PERSIST_KEYS if k in jw_state}, f, indent=4)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, JW_SETTINGS_FILE)
    except Exception as e:
        logger.error(f"[JW SETTINGS] Save failed: {e}")

def load_jw_config():
    if os.path.exists(JW_SETTINGS_FILE):
        try:
            with open(JW_SETTINGS_FILE, 'r') as f:
                saved_data = json.load(f)
                saved_data["relay_num"] = 5
                jw_state.update(saved_data)
                print("JW Config Loaded Successfully.")
        except Exception as e:
            print(f"Error loading JW config: {e}")

    # Ensure clean CSV header with no trailing empty lines
    if not os.path.exists(JW_LOG_FILE):
        with open(JW_LOG_FILE, 'w') as f:
            f.write("timestamp,v,c,soc,temp\n")
    else:
        # Sanitize on startup: remove empty/corrupt lines
        try:
            with open(JW_LOG_FILE, 'r') as f:
                clean_lines = [line.replace('\x00', '').strip() for line in f if line.replace('\x00', '').strip()]
            if not clean_lines:
                clean_lines = ["timestamp,v,c,soc,temp"]
            with open(JW_LOG_FILE, 'w') as f:
                f.write("\n".join(clean_lines) + "\n")
        except Exception as e:
            logger.error(f"[JW CSV SANITIZE] Error: {e}")

load_jw_config()

def jw_timer_thread():
    if jw_state.get("thread_running"): return
    jw_state["thread_running"] = True
    pin = relay_pins[jw_state["relay_num"]]
    try:
        while jw_state["countdown"] > 0:
            if wiringpi.digitalRead(pin) == wiringpi.HIGH: 
                jw_state["countdown"] = 0
                break
            time.sleep(1)
            jw_state["countdown"] -= 1
            if jw_state["countdown"] <= 0:
                with _jw_charge_lock:
                    wiringpi.digitalWrite(pin, wiringpi.HIGH)
                    _jw_mark_stopped(hold_today=jw_state.get("auto_started"))
                log_event(f"James Watt: Timer Finished. Relay {jw_state['relay_num']} OFF.")
    finally: jw_state["thread_running"] = False

# ---- Charge control: one place decides, called on every BMS packet, every 60 s and at boot ----
_jw_charge_lock = threading.RLock()

def _jw_relay_on():
    return wiringpi.digitalRead(relay_pins[jw_state["relay_num"]]) == wiringpi.LOW

def _jw_mark_stopped(hold_today=False):
    """Relay is OFF: keep the saved flags truthful. hold_today pauses auto-charge until tomorrow."""
    jw_state["is_charging"] = False
    jw_state["auto_started"] = False
    jw_state["started_in_window"] = False
    jw_state["countdown"] = 0
    if hold_today:
        jw_state["auto_hold_date"] = datetime.now().strftime("%Y-%m-%d")
    _save_jw_settings()

JW_EVENT_LOG = os.path.join(BASE_DIR, 'solar/jw_charge_events.log')
JW_EVENT_LOG_MAX = 200_000  # bytes; keep the newer half when it grows past this

def _jw_event(message):
    """Charge start/stop audit trail: survives restarts, unlike print()."""
    log_event(message)
    logger.warning(f"[JW CHARGE] {message}")
    try:
        if os.path.exists(JW_EVENT_LOG) and os.path.getsize(JW_EVENT_LOG) > JW_EVENT_LOG_MAX:
            with open(JW_EVENT_LOG, 'r') as f:
                keep = f.readlines()[-500:]
            with open(JW_EVENT_LOG, 'w') as f:
                f.writelines(keep)
        with open(JW_EVENT_LOG, 'a') as f:
            f.write(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} {message}\n")
    except Exception as e:
        logger.error(f"[JW EVENT LOG] Write failed: {e}")

def _jw_telemetry_fresh():
    ts = jw_state.get("last_bms_ts") or 0
    return ts > 0 and (time.time() - ts) <= jw_charge.TELEMETRY_MAX_AGE

def _jw_apply_charge_control(v, soc, source="packet"):
    """Evaluate the charge rules and switch relay 5 if needed.
    Stale/missing telemetry never starts a charge and stops a running one."""
    fresh = v > 0 and _jw_telemetry_fresh()
    pin = relay_pins[jw_state["relay_num"]]
    with _jw_charge_lock:
        relay_on = _jw_relay_on()
        if jw_state.get("is_charging") and not relay_on:
            _jw_mark_stopped()  # relay was switched off elsewhere; don't stay stuck "charging"
        action, reason = jw_charge.decide(jw_state, v, soc, relay_on, datetime.now(), fresh)
        if action in jw_charge.STOP_ACTIONS:
            wiringpi.digitalWrite(pin, wiringpi.HIGH)
            if action == jw_charge.STOP_VOLTAGE:
                jw_state["voltage_cutoff_date"] = datetime.now().strftime("%Y-%m-%d")
            _jw_mark_stopped()
            _jw_event(f"JW CHARGE STOP ({source}): {reason}. Relay OFF.")
        elif action in jw_charge.START_ACTIONS:
            wiringpi.digitalWrite(pin, wiringpi.LOW)
            jw_state["is_charging"] = True
            jw_state["auto_started"] = True
            _save_jw_settings()
            _jw_event(f"JW AUTO-CHARGE START ({source}): {reason}. Target {jw_state.get('target_soc')}% / {jw_state.get('target_v')}V max.")
            if jw_state["mode"] == "timer" and not jw_state.get("thread_running"):
                jw_state["countdown"] = jw_state["timer_sec"]
                threading.Thread(target=jw_timer_thread, daemon=True).start()

def _jw_periodic_charge_check(source="watchdog"):
    """Re-check rules with the last packet so a missed/late packet or a restart can't skip a trigger."""
    try:
        _jw_apply_charge_control(float(jw_state.get("v") or 0), int(jw_state.get("soc") or 0), source)
    except Exception as e:
        logger.error(f"[JW CHARGE] Periodic check error: {e}")

@app.route('/jw/flush', methods=['POST'])
def jw_flush_ram():
    _flush_jw_ram_on_exit()
    return jsonify({'status': 'success', 'flushed': len(getattr(jw_realtime_update, 'ram_lines', []))})

@app.route('/jw/settings', methods=['GET', 'POST'])
def handle_jw_settings():
    if request.method == 'GET':
        if session.get('user_role') not in ['admin', 'member']: return jsonify({'status': 'error', 'message': 'Unauthorized'}), 401
        return jsonify(jw_state)
    if request.method == 'POST':
        if session.get('user_role') != 'admin': return jsonify({'status': 'error', 'message': 'Access Denied'}), 403
        data = request.json or {}
        jw_state.update({k: v for k, v in data.items() if k in JW_CONFIG_KEYS})  # runtime flags stay server-owned
        _save_jw_settings()
        _jw_periodic_charge_check("settings saved")  # new trigger/window applies right away
        return jsonify({"status": "success"})

JW_MAX_LOG_LINES = 1000

@app.route('/bms/update', methods=['GET', 'POST'])
def jw_realtime_update():
    # Safely parse JSON, form POST, or GET query params from ESP32
    if request.method == 'POST':
        data = request.get_json(silent=True) or request.form.to_dict() or request.args.to_dict() or {}
    else:
        data = request.args.to_dict() or {}

    try:
        v = float(data.get('v') or data.get('voltage') or data.get('volts') or 0.0)
    except (ValueError, TypeError):
        v = 0.0
    try:
        c = float(data.get('c') or data.get('current') or data.get('amps') or 0.0)
    except (ValueError, TypeError):
        c = 0.0
    try:
        soc = int(float(data.get('soc') or data.get('battery') or 0))
    except (ValueError, TypeError):
        soc = 0
    try:
        t = float(data.get('t') or data.get('temp') or data.get('temperature') or 0.0)
    except (ValueError, TypeError):
        t = 0.0

    # Only append if valid telemetry was received
    if v > 0.0:
        jw_state["last_bms_ts"] = time.time()
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        new_line = f"{ts},{v},{c},{soc},{t}"

        if not hasattr(jw_realtime_update, "ram_lines"):
            try:
                with open(JW_LOG_FILE, 'r') as f:
                    jw_realtime_update.ram_lines = [l.replace('\x00', '').strip() for l in f if l.replace('\x00', '').strip()]
            except FileNotFoundError:
                jw_realtime_update.ram_lines = ["timestamp,v,c,soc,temp"]
            jw_realtime_update.last_flush = time.time()

        jw_state["v"], jw_state["c"], jw_state["soc"] = v, c, soc  # latest values for the periodic check
        jw_realtime_update.ram_lines.append(new_line)
        if len(jw_realtime_update.ram_lines) > JW_MAX_LOG_LINES + 1:
            jw_realtime_update.ram_lines = [jw_realtime_update.ram_lines[0]] + jw_realtime_update.ram_lines[-JW_MAX_LOG_LINES:]

        if time.time() - jw_realtime_update.last_flush >= 172800:
            jw_realtime_update.last_flush = time.time()
            with open(JW_LOG_FILE, 'w') as f:
                f.write("\n".join(jw_realtime_update.ram_lines) + "\n")

    # Charge cutoffs + auto-charge trigger (rules in jw_charge.py)
    if v > 0.0:
        try:
            _jw_apply_charge_control(v, soc, "packet")
        except Exception as e:
            log_event(f"JW CHARGE CONTROL ERROR: {e}")

    # Auto-stop discharge (turn AC breaker back ON) when target SOC OR 24.8V safety floor is met
    if jw_state.get("is_discharging"):
        d_target = float(jw_state.get("discharge_target_soc", 50))
        soc_hit = (soc > 0 and soc <= d_target)
        volt_hit = (v > 10.0 and v <= 24.8)
        if soc_hit or volt_hit:
            sw = jw_state.get("discharge_switch", "")
            ok = True
            if "_" in sw:
                dev_id, dp_str = sw.rsplit("_", 1)
                ok = trigger_inv_tuya_device(dev_id, int(dp_str), True)
            if ok:
                jw_state["is_discharging"] = False
                _save_jw_settings()
                reason = f"SOC {soc}% <= {d_target}%" if soc_hit else f"Voltage {v}V <= 24.8V safety floor"
                log_event(f"JW DISCHARGE COMPLETE ({reason}). AC Breaker verified ON.")
            else:
                log_event(f"JW DISCHARGE WARNING: Cutoff triggered ({soc}% / {v}V) but Tuya breaker did not confirm ON — will retry on next packet!")

    if v > 0.0:
        _evaluate_nas_lifepo4_shutdown(v, soc)
    return jsonify({"status": "logged", "mode": jw_state["mode"], "relay_on": _jw_relay_on(), "is_discharging": bool(jw_state.get("is_discharging"))})

@app.route('/bms/graph_data', methods=['GET'])
def get_bms_graph_data():
    try:
        if hasattr(jw_realtime_update, "ram_lines") and jw_realtime_update.ram_lines:
            lines = list(jw_realtime_update.ram_lines)
        elif os.path.exists(JW_LOG_FILE):
            with open(JW_LOG_FILE, 'r') as f:
                lines = [line.replace('\x00', '').strip() for line in f if line.replace('\x00', '').strip()]
        else:
            return jsonify([])
        results = []
        for line in lines:
            parts = [p.strip() for p in line.split(',')]
            if len(parts) >= 4:
                try:
                    float(parts[1])  # Ensure voltage is numeric
                    results.append({
                        "timestamp": parts[0],
                        "v": parts[1],
                        "c": parts[2] if len(parts) > 2 else "0.0",
                        "soc": parts[3] if len(parts) > 3 else "0",
                        "temp": parts[4] if len(parts) > 4 else "0.0"
                    })
                except (ValueError, TypeError):
                    continue
        return jsonify(results[-288:])
    except Exception as e:
        logger.error(f"[BMS GRAPH DATA] Error: {e}")
        return jsonify([])

@app.route('/bms/history', methods=['GET'])
def get_bms_history():
    try:
        if hasattr(jw_realtime_update, "ram_lines") and jw_realtime_update.ram_lines:
            lines = list(jw_realtime_update.ram_lines)
        elif os.path.exists(JW_LOG_FILE):
            with open(JW_LOG_FILE, 'r') as f:
                lines = [line.replace('\x00', '').strip() for line in f if line.replace('\x00', '').strip()]
        else:
            return jsonify([])
        for line in reversed(lines):
            parts = [p.strip() for p in line.split(',')]
            if len(parts) >= 4:
                try:
                    float(parts[1])  # Ensure voltage is numeric
                    return jsonify([{
                        "timestamp": parts[0],
                        "v": parts[1],
                        "c": parts[2] if len(parts) > 2 else "0.0",
                        "soc": parts[3] if len(parts) > 3 else "0",
                        "temp": parts[4] if len(parts) > 4 else "0.0"
                    }])
                except (ValueError, TypeError):
                    continue
        return jsonify([])
    except Exception as e:
        logger.error(f"[BMS HISTORY] Error: {e}")
        return jsonify([])

@app.route('/jw/control', methods=['POST'])
def jw_control():
    action = request.json.get('action')
    pin = relay_pins[jw_state["relay_num"]]
    with _jw_charge_lock:
        if action == "start":
            wiringpi.digitalWrite(pin, wiringpi.LOW)
            jw_state["is_charging"] = True
            jw_state["auto_started"] = False
            jw_state["voltage_cutoff_date"] = ""
            jw_state["auto_hold_date"] = ""
            jw_state["started_in_window"] = jw_charge.window_open(jw_state, datetime.now())
            _save_jw_settings()
            _jw_event("JW MANUAL START (Power tab). Stops at target SOC / max voltage / no BMS data.")
            if jw_state["mode"] == "timer" and not jw_state.get("thread_running"):
                jw_state["countdown"] = jw_state["timer_sec"]
                threading.Thread(target=jw_timer_thread, daemon=True).start()
        else:
            wiringpi.digitalWrite(pin, wiringpi.HIGH)
            _jw_mark_stopped(hold_today=True)  # manual stop: no auto re-start until tomorrow
            _jw_event("JW MANUAL STOP (Power tab). Auto-charge paused until tomorrow.")
    return jsonify({"status": "ok"})

@app.route('/jw/discharge', methods=['POST'])
def jw_discharge_control():
    if session.get('user_role') != 'admin':
        return jsonify({'status': 'error', 'message': 'Access Denied'}), 403
    data = request.json or {}
    action = data.get('action')
    if 'discharge_switch' in data:
        jw_state['discharge_switch'] = data['discharge_switch']
    if 'discharge_target_soc' in data and data['discharge_target_soc'] not in (None, ''):
        jw_state['discharge_target_soc'] = int(data['discharge_target_soc'])

    sw = jw_state.get('discharge_switch', '')
    if action in ('start', 'stop'):
        if '_' not in sw:
            return jsonify({'status': 'error', 'message': 'Select a Tuya smart switch first.'}), 400
        dev_id, dp_str = sw.rsplit('_', 1)
        if action == 'start':
            # Turn AC breaker OFF to discharge LiFePO4 via ideal diode
            trigger_inv_tuya_device(dev_id, int(dp_str), False)
            jw_state['is_discharging'] = True
            log_event(f"JW DISCHARGE STARTED: Breaker {sw} turned OFF (Target stop: {jw_state['discharge_target_soc']}% SOC).")
        else:
            # Turn AC breaker ON to stop discharging
            trigger_inv_tuya_device(dev_id, int(dp_str), True)
            jw_state['is_discharging'] = False
            log_event(f"JW DISCHARGE STOPPED: Breaker {sw} turned ON.")

    _save_jw_settings()
    return jsonify({'status': 'success', 'is_discharging': jw_state['is_discharging']})
    
JW_NET_CONFIG_FILE = os.path.join(BASE_DIR, 'solar/jw_config.json')

@app.route('/jw/network_settings', methods=['GET', 'POST'])
def handle_network_settings():
    # The Wi-Fi password is never sent to the browser, only whether one is saved.
    # The battery ESP32 reads it when it starts: home network only, and always with its token.
    esp32 = not session.get('user_role')
    if esp32 and (request.method != 'GET' or g.get('no_token') or request.headers.get('X-Forwarded-For')):
        return jsonify({"status": "error", "message": "Unauthorized"}), 401
    try:
        with open(JW_NET_CONFIG_FILE, 'r') as f:
            saved = json.load(f)
    except (OSError, ValueError):
        saved = {"ssid": "", "password": "", "mac": ""}
    saved.setdefault("server_ip", "10.0.100.40:5000")
    if request.method == 'POST':
        new = request.get_json(silent=True)
        if not isinstance(new, dict):
            return jsonify({"status": "error", "message": "Invalid network config"}), 400
        with open(JW_NET_CONFIG_FILE, 'w') as f:
            json.dump(safe_fields.network_to_save(new, saved), f)
        return jsonify({"status": "success", "message": "Network config saved"})
    return jsonify(saved if esp32 else safe_fields.network_for_browser(saved))

@app.route('/static/<path:filename>')
def custom_static(filename):
    return send_from_directory(os.path.join(BASE_DIR, 'static'), filename, as_attachment=True)

# --- SOLAR MONITORING BACKGROUND DAEMON ---
SOLAR_CSV_FILE = os.path.join(BASE_DIR, 'solar/solar_data.csv')
solar_live_data = {} 
last_solar_loop_time = time.time()  # heartbeat: last pass of solar_polling_thread
solar_history_cache = deque(maxlen=288)  # Keep 24-hr points in RAM (288 * 5m = 24h)

# Pre-populate RAM cache from disk once on startup & auto-repair missing headers
if os.path.exists(SOLAR_CSV_FILE):
    try:
        with open(SOLAR_CSV_FILE, 'r') as f:
            lines = [line.replace('\x00', '').strip() for line in f if line.replace('\x00', '').strip()]
        
        if lines:
            header_cols = [c.strip() for c in lines[0].split(',')]
            # If the CSV on disk still has the old 9-column header, rewrite the header line
            if 'Inv Temp (C)' not in header_cols or 'BMS Temp (C)' not in header_cols:
                correct_header = 'Time,PV Power (W),Battery SOC (%),Battery Power (W),Grid Power (W),Load Power (W),Daily Gen (kWh),Daily Import (kWh),Daily Consumed (kWh),Inv Temp (C),BMS Temp (C)'
                lines[0] = correct_header
                with open(SOLAR_CSV_FILE, 'w') as f:
                    f.write('\n'.join(lines) + '\n')

            reader = csv.DictReader(lines)
            for row in list(reader)[-288:]:
                # Catch any values dumped into None due to past misaligned headers
                if None in row and row[None]:
                    extra = row[None]
                    if len(extra) >= 2:
                        row['Inv Temp (C)'] = extra[0]
                        row['BMS Temp (C)'] = extra[1]
                    elif len(extra) == 1:
                        row['Inv Temp (C)'] = extra[0]
                solar_history_cache.append(row)
    except Exception as e:
        logger.error(f"[SOLAR CACHE INIT] Error: {e}")

SOLAR_CSV_HEADER = ['Time', 'PV Power (W)', 'Battery SOC (%)', 'Battery Power (W)', 'Grid Power (W)', 'Load Power (W)', 'Daily Gen (kWh)', 'Daily Import (kWh)', 'Daily Consumed (kWh)', 'Inv Temp (C)', 'BMS Temp (C)']
SOLAR_FLUSH_SECS = 3600  # hourly: at most 1h of history lost on power cut, light SD wear
_solar_pending_rows = []
_solar_pending_lock = threading.Lock()
_solar_last_flush = [time.time()]

def flush_solar_pending():
    """Append buffered solar rows to the CSV. Safe to call from any thread or exit path."""
    solar_health.flush()
    with _solar_pending_lock:
        rows = list(_solar_pending_rows)
        _solar_pending_rows.clear()
        _solar_last_flush[0] = time.time()
    if not rows:
        return
    try:
        file_exists = os.path.isfile(SOLAR_CSV_FILE)
        with open(SOLAR_CSV_FILE, mode='a', newline='') as f:
            writer = csv.writer(f)
            if not file_exists:
                writer.writerow(SOLAR_CSV_HEADER)
            writer.writerows(rows)
    except Exception as e:
        logger.error(f"[SOLAR CSV] Flush failed: {e}")
        with _solar_pending_lock:
            _solar_pending_rows[:0] = rows  # keep them for the next try

def solar_watchdog_thread():
    """Restarts flask if the polling loop itself hangs for over 20 minutes.
    A GoodWe/SEMS outage does not count: the loop keeps retrying and a restart cannot fix it."""
    while True:
        time.sleep(60)
        if SOLAR_POLLING_ACTIVE:
            if time.time() - last_solar_loop_time > 1200:  # 20 minutes freeze threshold
                logger.error("[WATCHDOG] Solar polling frozen. Triggering service auto-restart...")
                flush_solar_pending()
                os._exit(1)
                break

Thread(target=solar_watchdog_thread, daemon=True).start() 

# Phone alerts (ntfy on the NAS). Its switches are separate from the voice switches.
ntfy = ntfy_alerts.setup(app, os.path.join(BASE_DIR, 'config/ntfy_settings.json'))
# Camera list (built-in + added in Settings → CCTV) and its order. See cctv_cameras.py.
cctv_cameras.setup(os.path.join(BASE_DIR, 'config/cctv_cameras.json'))
# PTZ nudges for the CCTV tab (all signed-in users). Camera list = CCTV alarm cameras. See cctv_ptz.py.
cctv_ptz.setup(app, lambda: _cctv_live_cameras())
# Saved home position + auto-return when idle. See cctv_ptz_home.py.
cctv_ptz_home.setup(app, lambda: _cctv_live_cameras(), os.path.join(BASE_DIR, 'data/cctv_ptz_home.json'))
# Listen and hold-to-talk for all members. See cctv_audio.py.
cctv_audio.setup(app, lambda: _cctv_live_cameras(),
                 os.path.join(BASE_DIR, 'data/cctv_talk'))
# Per-camera Listen/Talk volume (Settings → CCTV). See cctv_audio_levels.py.
cctv_audio_levels.setup(app, lambda: _cctv_known_cameras(),
                        lambda cams: cctv_audio.caps_for(cams, cctv_audio.stream_names()),
                        os.path.join(BASE_DIR, 'data/cctv_audio_levels.json'))
# Record button on each camera; the NAS records. See cctv_record.py.
cctv_record.setup(app, lambda: _cctv_live_cameras())
# movies.rmdonesa.com sign-in gate (NPM auth_request). See movies_gate.py.
movies_gate.setup(app, auth_sessions, WHITELISTED_USERS)
# redtop.rmdonesa.com (billing) sign-in gate. BILLING_USERS="a@example.com,b@example.com". See billing_gate.py.
billing_devices = AuthSessions(os.path.join(BASE_DIR, 'data/billing_devices.json'), billing_gate.PASS_MAX_AGE)
billing_gate.setup(app, auth_sessions, billing_devices, WHITELISTED_USERS,
                   billing_gate.parse_users(os.environ.get("BILLING_USERS", "")))
# Admin "View as member" switch. See view_as.py.
view_as.setup(app, WHITELISTED_USERS)

# Per-alert channels (TTS, Pushover, Telegram, ntfy family/admin), set on the Alerts tab. See alert_routes.py.
# Lambdas: these senders are defined further down this file.
route = alert_routes.setup(
    app, os.path.join(BASE_DIR, 'config/alert_routes.json'),
    say=lambda text: say(text),
    pushover=lambda *a, **k: send_pushover_notification(*a, **k),
    telegram=lambda *a, **k: send_telegram_notification(*a, **k),
    ntfy=ntfy,
    old_voice=lambda key: alert_config.get(key, True),
)

def _redtop_numbers():
    api = get_api("redtop")
    try:
        return mikrotik_overview.brief(api)
    finally:
        api.close()

# Is Redtop online? Card on Home (admin) and one alert per outage. See redtop_watch.py.
redtop = redtop_watch.setup(
    app, os.path.join(BASE_DIR, 'data/redtop_outage.json'), read_router=_redtop_numbers,
    notify=lambda title, text, back: route.send("redtop_offline", title, text, spoken=text, priority=3 if back else 4,
                                                link="https://opi.rmdonesa.com/#member-panel-tab"))
Thread(target=redtop.run, name='RedtopWatch', daemon=True).start()

SOLAR_TAB_URL = "https://opi.rmdonesa.com/#solar-tab"

def solar_notice(alert, spoken, title, phone=True, priority=3, key=None, every=0):
    """Send a solar event wherever its route on the Alerts tab says."""
    route.send(alert, title, spoken, spoken=spoken, phones=phone, priority=priority, key=key, every=every,
               link=SOLAR_TAB_URL)

def temperature_push(alert, title, message, spoken, priority=0, sound="pushover"):
    route.send(alert, title, message, spoken=spoken, priority=5 if priority else 4, push_priority=priority,
               sound=sound, link=SOLAR_TAB_URL)

def _solar_alarm_channels(title, message, spoken, urgent):
    """Alert senders for solar_alarms.py, as ticked for 'Inverter alarms' on the Alerts tab."""
    return route.senders("inverter_alarm", title, message, spoken=spoken, priority=4 if urgent else 3,
                         push_priority=1 if urgent else 0, link=SOLAR_TAB_URL)

# Live readings: inverter on the LAN first, SEMS+ cloud second (solar_source.py)
_sems_cloud = DirectSEMS(system_id=os.environ.get("SEMS_SYSTEM_ID"), account=os.environ.get("SEMS_ACCOUNT"),
                         password=os.environ.get("SEMS_PASSWORD"))
try:
    solar_source = solar_health.setup(app, os.path.join(BASE_DIR, 'solar'), _sems_cloud, lambda: SOLAR_POLLING_ACTIVE,
                                       _solar_alarm_channels)
except Exception as e:
    logger.error(f"[SOLAR METRICS] Disabled, using the cloud only: {e}")
    solar_source = _sems_cloud  # the dashboard and its alarms must start regardless

def clean_pf_val(val):
    """Helper to extract numbers from strings like '2187.9(W)'"""
    if isinstance(val, str) and '(W)' in val:
        try: return float(val.replace('(W)', '').strip())
        except: return 0.0
    return float(val) if val else 0.0


SOLAR_INSUFFICIENT_START_HOUR = 8  # Skip sunrise ramp; clear-sky PV reaches ~3.0-4.1 kW by 8:00 AM year-round

def should_alert_solar_insufficient(now_hour, pv_w, batt_w):
    """True when daytime solar should cover the load but battery is discharging >100 W."""
    return now_hour >= SOLAR_INSUFFICIENT_START_HOUR and pv_w > 0 and batt_w < -100


def solar_polling_thread():
    global SOLAR_POLLING_ACTIVE, solar_live_data, alert_config, current_cpu_temp, last_solar_loop_time
    
    BATTERY_CAPACITY_WH = 30720.0  # 2 x CFE-WL15VE, 15.36 kWh each (nameplate)
    discharge_history = deque(maxlen=6)
    charge_history = deque(maxlen=6)

    # --- STATE VARIABLES ---
    is_overload_notified = False
    peak_sun_notified = False
    sunset_notified = False
    pi_temp_notified = False
    last_notified_soc = 0
    last_discharge_alert_time = 0
    is_first_run = True

    # --- THERMAL EDGE-TRIGGER FLAGS (WITH HYSTERESIS) ---
    inv_warn_fired = False
    inv_crit_fired = False
    bms_warn_fired = False
    bms_crit_fired = False

    while True:
        last_solar_loop_time = time.time()
        if not SOLAR_POLLING_ACTIVE:
            print("[SOLAR] Thread is paused. Waiting...")
            time.sleep(60)
            continue

        try:
            station_data = solar_source.get_station_data()

            if not station_data or not station_data.get('inverter'):
                print("[SOLAR] No data from the inverter or SEMS, retrying in 60s...")
                time.sleep(60)
                continue

            inv_obj = station_data['inverter'][0]
            inv_data = inv_obj.get('d', {})
            inv_full = inv_obj.get('invert_full', {})
            pf = station_data.get('powerflow', {})

            # Primary Power Values
            pv_w = clean_pf_val(pf.get('pv', '0'))
            batt_w = clean_pf_val(pf.get('bettery', pf.get('battery', '0')))
            grid_w = clean_pf_val(pf.get('grid', '0'))
            load_w = clean_pf_val(pf.get('load', '0'))
            soc_perc = float(pf.get('soc', inv_data.get('soc', '0%').replace('%', '') or 0))

            # Sign convention: batteryStatus == -1 means discharging (flowing out of battery)
            if pf.get('betteryStatus', 0) == -1:
                batt_w = -abs(batt_w)
            elif pf.get('betteryStatus', 0) == 1 and batt_w < 0:
                batt_w = abs(batt_w)

            # --- EXTRACT EXPANDED INVERTER & BATTERY PARAMETERS ---
            output_v = float(inv_data.get('vac1', 0.0))
            output_c = float(str(inv_data.get('output_current', '')).replace('A', '').strip() or 0.0)
            output_freq = float(inv_data.get('fac1', 60.0))
            inv_temp = float(inv_obj.get('tempperature') or inv_data.get('innerTemp', 0.0) or 0.0)
            pv1_v = float(inv_data.get('vpv1', 0.0))
            pv1_c = float(inv_data.get('ipv1', 0.0))
            pv2_v = float(inv_data.get('vpv2', 0.0))
            pv2_c = float(inv_data.get('ipv2', 0.0))
            batt_v = float(inv_data.get('vbatt', 0.0))
            batt_c = float(inv_data.get('ibatt', 0.0))
            output_c = float(str(inv_data.get('output_current', '')).replace('A', '').strip() or 0.0)
            output_freq = float(inv_data.get('fac1', 0.0))
            inv_temp = float(inv_obj.get('tempperature') or inv_data.get('innerTemp', 0.0) or 0.0)

            # BMS battery detailed metrics
            batt_detail_list = inv_full.get('more_batterys', [])
            bms_temp = float(batt_detail_list[0].get('bms_temperature', 0.0)) if batt_detail_list else 0.0
            soh_str = str(inv_data.get('soh', '100%'))
            backup_pwr = float(inv_full.get('pbackup', 0.0))
            charge_limit = float(inv_full.get('bms_charge_i_max', 0.0))
            discharge_limit = float(inv_full.get('bms_discharge_i_max', 225.0))

            def split_dc(string_val):
                if not string_val or '/' not in str(string_val): return 0.0, 0.0
                try:
                    v_part, a_part = string_val.replace('V', '').replace('A', '').split('/')
                    return float(v_part), float(a_part)
                except Exception:
                    return 0.0, 0.0

            if pv1_v == 0.0 and pv1_c == 0.0:
                pv1_v, pv1_c = split_dc(inv_data.get('dc_input1', '0V/0A'))
            if pv2_v == 0.0 and pv2_c == 0.0:
                pv2_v, pv2_c = split_dc(inv_data.get('dc_input2', '0V/0A'))

            def parse_battery_str(string_val):
                if not string_val or '/' not in str(string_val): return 0.0, 0.0
                try:
                    parts = string_val.replace('V', '').replace('A', '').replace('W', '').split('/')
                    return float(parts[0]), float(parts[1])
                except Exception:
                    return 0.0, 0.0

            if batt_v == 0.0 and batt_c == 0.0:
                batt_v, batt_c = parse_battery_str(inv_data.get('battery', '0V/0A/0W'))

            # --- VOICE NOTIFICATION LOGIC ---
            # Each event speaks (its own switch) and goes to ntfy (the Solar switch): see solar_notice.
            now_hour = datetime.now().hour
            if should_alert_solar_insufficient(now_hour, pv_w, batt_w):
                current_time = time.time()
                if current_time - last_discharge_alert_time >= 900:
                    if not is_first_run:
                        solar_notice("high_discharge",
                                     f"Warning. Solar insufficient. Drawing {int(abs(batt_w))} watts from battery.",
                                     "Solar insufficient", key="discharge", every=3 * 3600)
                    last_discharge_alert_time = current_time
            else:
                last_discharge_alert_time = 0

            current_soc_int = int(soc_perc)
            if current_soc_int <= 25 and current_soc_int < last_notified_soc and not is_first_run:
                # Spoken at every percent; phones only when passing 25, 20, 15, 10 and 5.
                passed = any(current_soc_int <= step < last_notified_soc for step in (25, 20, 15, 10, 5))
                solar_notice("low_soc", f"Battery at {current_soc_int} percent.", "Low battery",
                             phone=passed, priority=4)

            if current_soc_int == 100 and last_notified_soc < 100 and not is_first_run:
                solar_notice("full_charge", "Solar Battery fully charged.", "Battery full",
                             key="full", every=3 * 3600)

            last_notified_soc = current_soc_int

            if load_w > 7000:
                if not is_overload_notified:
                    if not is_first_run:
                        solar_notice("overload_warning",
                                     f"Warning. System load is very high at {int(load_w)} watts.",
                                     "Inverter overload", priority=4, key="overload", every=600)
                    is_overload_notified = True
            else:
                is_overload_notified = False

            if pv_w > 5000 and not peak_sun_notified:
                if not is_first_run:
                    solar_notice("peak_sun",
                                 f"Solar production is high. Currently harvesting {round(pv_w/1000, 1)} kilowatts.",
                                 "Peak sun", priority=2, key="peak", every=6 * 3600)
                peak_sun_notified = True
            elif pv_w < 4000:
                peak_sun_notified = False

            if now_hour >= 16 and pv_w < 15:
                if not sunset_notified:
                    if not is_first_run:
                        solar_notice("sunset_alert", "Solar production has ended for the day.", "Sunset", priority=2)
                    sunset_notified = True
            elif now_hour < 12 and pv_w > 50:
                sunset_notified = False

            if current_cpu_temp:
                if current_cpu_temp > 75:
                    if not pi_temp_notified:
                        if not is_first_run:
                            pi_text = f"Alert. Orange Pi temperature is high at {int(current_cpu_temp)} degrees."
                            route.send("pi_thermal", "Orange Pi is hot", pi_text, spoken=pi_text, priority=4,
                                       key="pi_temp", every=1800)
                        pi_temp_notified = True
                else:
                    pi_temp_notified = False

            # --- INVERTER CORE TEMPERATURE ESCALATION ---
            if inv_temp > 0.0 and not is_first_run:
                # Level 2: Critical (>= 65°C)
                if inv_temp >= 65.0:
                    if not inv_crit_fired:
                        inv_crit_fired = True
                        inv_warn_fired = True  # Suppress lower tier
                        temperature_push(
                            "inverter_temp",
                            "🚨 CRITICAL: Inverter Overheat",
                            f"Inverter Core Temperature reached {inv_temp:.1f}°C!",
                            f"Warning! Inverter temperature is critical at {int(inv_temp)} degrees!",
                            priority=1,
                            sound="siren"
                        )
                # Level 1: Warning (>= 55°C)
                elif inv_temp >= 55.0:
                    if not inv_warn_fired and not inv_crit_fired:
                        inv_warn_fired = True
                        temperature_push(
                            "inverter_temp",
                            "⚠️ Inverter High Temp Warning",
                            f"Inverter Core Temperature reached {inv_temp:.1f}°C.",
                            f"Notice. Inverter temperature is elevated at {int(inv_temp)} degrees.",
                            priority=0,
                            sound="intermission"
                        )
                # Hysteresis Reset
                if inv_temp <= 62.0:
                    inv_crit_fired = False
                if inv_temp <= 52.0:
                    inv_warn_fired = False

            # --- BMS BATTERY TEMPERATURE ESCALATION ---
            if bms_temp > 0.0 and not is_first_run:
                # Level 2: Critical (>= 52°C)
                if bms_temp >= 52.0:
                    if not bms_crit_fired:
                        bms_crit_fired = True
                        bms_warn_fired = True
                        temperature_push(
                            "battery_temp",
                            "🚨 CRITICAL: Battery Temp High",
                            f"BMS Battery Temperature reached {bms_temp:.1f}°C!",
                            f"Warning! Solar battery temperature is critical at {int(bms_temp)} degrees!",
                            priority=1,
                            sound="siren"
                        )
                # Level 1: Warning (>= 45°C)
                elif bms_temp >= 45.0:
                    if not bms_warn_fired and not bms_crit_fired:
                        bms_warn_fired = True
                        temperature_push(
                            "battery_temp",
                            "⚠️ Battery High Temp Warning",
                            f"BMS Battery Temperature reached {bms_temp:.1f}°C.",
                            f"Notice. Solar battery temperature is elevated at {int(bms_temp)} degrees.",
                            priority=0,
                            sound="intermission"
                        )
                # Hysteresis Reset
                if bms_temp <= 49.0:
                    bms_crit_fired = False
                if bms_temp <= 42.0:
                    bms_warn_fired = False

            is_first_run = False

            # --- REFINED CHARGE/DISCHARGE ESTIMATIONS ---
            time_left_str = "N/A"
            target_time_str = "N/A"
            estimate_label = ""
            show_estimate = False

            # 1. Discharging Case (drain down to 20% safety threshold)
            if batt_w < -15 and soc_perc > 21:
                show_estimate = True
                charge_history.clear()
                discharge_history.append(abs(batt_w))
                avg_discharge = sum(discharge_history) / len(discharge_history)
                wh_remaining = ((soc_perc - 21) / 100.0) * BATTERY_CAPACITY_WH

                if avg_discharge > 30:
                    hours_left = wh_remaining / avg_discharge
                    if hours_left < 48:
                        target_date = datetime.now() + timedelta(hours=hours_left)
                        hrs = int(hours_left)
                        mins = int((hours_left - hrs) * 60)
                        time_left_str = f"{hrs}h {mins}m"
                        target_time_str = target_date.strftime('%b %d, %I:%M %p')
                    else:
                        time_left_str = "> 48h"
                        target_time_str = "Minimal drain"
                else:
                    time_left_str = "> 48h"
                    target_time_str = "Minimal drain"
                estimate_label = "until 21%"

            # 2. Charging Case (fill up to 100%)
            elif batt_w > 15 and soc_perc < 100:
                show_estimate = True
                discharge_history.clear()
                charge_history.append(batt_w)
                avg_charge = sum(charge_history) / len(charge_history)
                wh_to_fill = ((100 - soc_perc) / 100.0) * BATTERY_CAPACITY_WH

                if avg_charge > 30:
                    hours_left = wh_to_fill / avg_charge
                    if hours_left < 48:
                        target_date = datetime.now() + timedelta(hours=hours_left)
                        hrs = int(hours_left)
                        mins = int((hours_left - hrs) * 60)
                        time_left_str = f"{hrs}h {mins}m"
                        target_time_str = target_date.strftime('%b %d, %I:%M %p')
                    else:
                        time_left_str = "> 48h"
                        target_time_str = "Slow top-off"
                else:
                    time_left_str = "> 48h"
                    target_time_str = "Slow top-off"
                estimate_label = "until 100%"

            # 3. Full Battery Idle Case
            elif soc_perc >= 100 and abs(batt_w) <= 15:
                show_estimate = True
                discharge_history.clear()
                charge_history.clear()
                time_left_str = "Fully Charged"
                target_time_str = "Floating / Standby"
                estimate_label = "at 100%"

            else:
                discharge_history.clear()
                charge_history.clear()

            live = {
                "pv": pv_w, "load": load_w, "grid": grid_w, "battery_w": batt_w, "soc": soc_perc,
                "status": inv_data.get('warning', 'Normal'), "grid_v": inv_data.get('vac1', 0),
                "daily_gen": inv_data.get('eDay', 0), "time_left": time_left_str, "target_time": target_time_str,
                "estimate_label": estimate_label, "show_estimate": show_estimate,
                "last_updated": datetime.now().strftime('%b %d, %I:%M %p'),
                "work_mode": inv_data.get('work_mode', 'Normal'),
                "output_v": output_v,
                "output_c": output_c,
                "output_freq": output_freq,
                "pv1_v": pv1_v,
                "pv1_c": pv1_c,
                "pv2_v": pv2_v,
                "pv2_c": pv2_c,
                "batt_v": batt_v,
                "batt_c": batt_c,
                "inv_temp": inv_temp,
                "bms_temp": bms_temp,
                "soh": soh_str,
                "backup_power": backup_pwr,
                "bms_charge_limit": charge_limit,
                "bms_discharge_limit": discharge_limit
            }
            try:
                live["available"] = solar_available.for_live(live, solar_health.get_store(), datetime.now())
            except Exception as e:
                live["available"] = None
                print(f"[SOLAR] Available estimate failed: {e}")
            solar_live_data = live  # publish only once complete

            now_ts = datetime.now().strftime('%Y-%m-%d %H:%M')
            e_day = inv_data.get('eDay', 0)
            e_buyd = inv_data.get('ebuyd', 0)
            e_use = inv_data.get('euseDay', 0)

            # 1. Update in-memory deque (instant read cache)
            solar_history_cache.append({
                'Time': now_ts,
                'PV Power (W)': str(pv_w),
                'Battery SOC (%)': str(soc_perc),
                'Battery Power (W)': str(batt_w),
                'Grid Power (W)': str(grid_w),
                'Load Power (W)': str(load_w),
                'Daily Gen (kWh)': str(e_day),
                'Daily Import (kWh)': str(e_buyd),
                'Daily Consumed (kWh)': str(e_use),
                'Inv Temp (C)': str(inv_temp),
                'BMS Temp (C)': str(bms_temp),
                'Available (W)': (live["available"] or {}).get("w")
            })

            # 2. Buffer in RAM and flush to SD card every hour (12 rows)
            with _solar_pending_lock:
                _solar_pending_rows.append([now_ts, pv_w, soc_perc, batt_w, grid_w, load_w, e_day, e_buyd, e_use, inv_temp, bms_temp])
            if time.time() - _solar_last_flush[0] >= SOLAR_FLUSH_SECS:
                flush_solar_pending()

        except Exception as e:
            print(f"[SOLAR] Polling runtime failed: {e}")

        time.sleep(300)

# Start the Solar Thread
Thread(target=solar_polling_thread, daemon=True).start()

@app.route('/api/toggle_solar', methods=['POST'])
def toggle_solar():
    global SOLAR_POLLING_ACTIVE
    SOLAR_POLLING_ACTIVE = not SOLAR_POLLING_ACTIVE
    return {"status": "success", "message": f"Solar polling is now {'ACTIVE' if SOLAR_POLLING_ACTIVE else 'PAUSED'}"}

@app.route('/solar/live', methods=['GET'])
def get_solar_live_data():
    return jsonify(solar_live_data)

@app.route('/solar/graph_data', methods=['GET'])
def get_solar_graph_data():
    day = (request.args.get("date") or "").strip()
    if day:
        try:
            datetime.strptime(day, "%Y-%m-%d")
        except ValueError:
            return jsonify({"status": "error", "message": "Enter a valid date (YYYY-MM-DD)"}), 400
        rows, min_day = solar_health.day_graph(day)
        resp = jsonify(rows)
        if min_day:
            resp.headers["X-Solar-Min-Date"] = min_day
        return resp
    sanitized = []
    # Only the last 24h: after a restart the cache is refilled from the CSV tail,
    # which can be weeks old and would pin the time axis to stale dates.
    cutoff = datetime.now() - timedelta(hours=24)
    for item in list(solar_history_cache):
        try:
            row = dict(item)
            try:
                if datetime.strptime(str(row.get("Time") or "").strip(), '%Y-%m-%d %H:%M') < cutoff:
                    continue
            except ValueError:
                pass
            # Catch extra fields if any row still has misaligned columns
            if None in row and row[None]:
                extra = row[None]
                if len(extra) >= 2:
                    row['Inv Temp (C)'] = extra[0]
                    row['BMS Temp (C)'] = extra[1]
                elif len(extra) == 1:
                    row['Inv Temp (C)'] = extra[0]

            def safe_f(key):
                val = row.get(key)
                if val in [None, "", "None"]:
                    return 0.0
                try:
                    return float(val)
                except (ValueError, TypeError):
                    return 0.0

            def safe_opt(key):
                val = row.get(key)
                if val in [None, "", "None"]:
                    return None
                try:
                    res = float(val)
                    return res if res > 0.0 else None
                except (ValueError, TypeError):
                    return None

            sanitized.append({
                "Time": str(row.get("Time") or row.get("time") or ""),
                "PV Power (W)": safe_f("PV Power (W)"),
                "Battery SOC (%)": safe_f("Battery SOC (%)"),
                "Battery Power (W)": safe_f("Battery Power (W)"),
                "Grid Power (W)": safe_f("Grid Power (W)"),
                "Load Power (W)": safe_f("Load Power (W)"),
                "Daily Gen (kWh)": safe_f("Daily Gen (kWh)"),
                "Daily Import (kWh)": safe_f("Daily Import (kWh)"),
                "Daily Consumed (kWh)": safe_f("Daily Consumed (kWh)"),
                "Inv Temp (C)": safe_opt("Inv Temp (C)"),
                "BMS Temp (C)": safe_opt("BMS Temp (C)"),
                "Available (W)": safe_opt("Available (W)")
            })
        except Exception as parse_e:
            logger.error(f"[SOLAR GRAPH DATA] Row parse error: {parse_e}")
            continue
    resp = jsonify(sanitized)
    store = solar_health.get_store()
    if store is not None:
        min_day = store.sample_date_bounds()[0]
        if min_day:
            resp.headers["X-Solar-Min-Date"] = min_day
    return resp

# ==============================================================================
# 8. LIVE TELEMETRY SWITCH OVERLAYS (CCTV Map Actions)
# ==============================================================================

CCTV_MAP_FILE = os.path.join(BASE_DIR, 'tuya/cctv_tuya_mappings.json')

def load_cctv_mappings():
    if os.path.exists(CCTV_MAP_FILE):
        try:
            with open(CCTV_MAP_FILE, 'r') as f: return json.load(f)
        except: return {}
    return {}

def save_cctv_mappings(mappings):
    try:
        with open(CCTV_MAP_FILE, 'w') as f: json.dump(mappings, f, indent=4)
        return True
    except: return False

def execute_trickle_pulse(device_id, dp):
    try:
        with open(DEVICES_FILE, 'r') as f: devices = json.load(f)
        device = next((d for d in devices if d['id'] == device_id), None)
        if not device or 'ip' not in device or 'key' not in device: return
        dev = tinytuya.OutletDevice(device_id, device['ip'], device['key'])
        dev.set_version(float(device.get('version', 3.3)))
        dev.set_status(True, dp)
        time.sleep(1.0)
        dev.set_status(False, dp)
    except Exception as e: logger.error(f"[CCTV-TUYA] Trickle pulse exception: {e}")


_CCTV_PROXY_SESSION = requests.Session()
_cctv_adapter = requests.adapters.HTTPAdapter(pool_connections=16, pool_maxsize=32)
_CCTV_PROXY_SESSION.mount("http://", _cctv_adapter)
_CCTV_PROXY_SESSION.mount("https://", _cctv_adapter)


def _cctv_signed_in():
    return session.get('user_role') in ('admin', 'member')


@app.route('/api/cctv_auth', methods=['GET', 'HEAD'])
def api_cctv_auth():
    """nginx auth_request target for NPM's /cctv/ and /cctv-ws: 204 if signed in, else 401.
    Empty body and no-store, so nginx never caches a yes for another viewer."""
    resp = make_response('', 204 if _cctv_signed_in() else 401)
    resp.headers['Cache-Control'] = 'no-store'
    return resp


@app.route('/cctv/<path:subpath>', methods=['GET', 'HEAD', 'OPTIONS'])
def proxy_cctv_mediamtx(subpath):
    if not _cctv_signed_in():
        return jsonify({'status': 'error', 'message': 'Unauthorized'}), 401
    target_url = f"http://10.0.100.5:8888/{subpath}"
    try:
        upstream = _CCTV_PROXY_SESSION.request(
            method=request.method,
            url=target_url,
            params=request.args,
            headers={k: v for k, v in request.headers if k.lower() not in ('host', 'connection', 'accept-encoding')},
            cookies=request.cookies,
            stream=True,
            allow_redirects=False,
            timeout=(4, 12),
        )
        excluded = {'content-encoding', 'transfer-encoding', 'connection', 'keep-alive'}
        headers = [
            (k, ('/cctv' + v if k.lower() == 'location' and v.startswith('/') and not v.startswith('/cctv/') else v))
            for k, v in upstream.headers.items()
            if k.lower() not in excluded
        ]
        if not any(k.lower() == 'cache-control' for k, _ in headers):
            if subpath.endswith('.m3u8'):
                headers.append(('Cache-Control', 'no-store'))
            elif subpath.endswith(('.ts', '.m4s', '.mp4', '.aac')):
                headers.append(('Cache-Control', 'public, max-age=15'))

        def generate():
            try:
                for chunk in upstream.iter_content(chunk_size=65536):
                    if chunk:
                        yield chunk
            finally:
                upstream.close()

        return Response(generate(), status=upstream.status_code, headers=headers, direct_passthrough=True)
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 502

@app.route('/api/cctv_tuya/config', methods=['GET', 'POST'])
def handle_cctv_tuya_config():
    if request.method == 'POST':
        if session.get('user_role') != 'admin': return jsonify({'status': 'error', 'message': 'Admin authorization required'}), 403
        if save_cctv_mappings(request.get_json(silent=True) or {}): return jsonify({'status': 'success', 'message': 'Mappings saved.'})
        return jsonify({'status': 'error', 'message': 'Failed write operation.'}), 500
    
    mappings, camera_list = load_cctv_mappings(), []
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(0.5)
            if sock.connect_ex(('10.0.100.5', 8888)) == 0:
                camera_list = cctv_cameras.ids()
    except Exception as e: logger.error(f"[CCTV-TUYA] Streams load exception: {e}")
    return jsonify({"mappings": mappings, "discovered_cameras": camera_list})

@app.route('/api/cctv_tuya/action', methods=['POST'])
def handle_cctv_tuya_action():
    if session.get('user_role') not in ['admin', 'member']: return jsonify({'status': 'error', 'message': 'Unauthorized'}), 401
    data = request.get_json(silent=True) or {}
    camera_id, action = data.get('camera_id'), data.get('action')
    mappings = load_cctv_mappings()
    device_info = mappings.get(camera_id)
    if not device_info: return jsonify({'status': 'error', 'message': 'No hardware Switch assigned.'}), 404
    dev_id, dp = device_info.get('device_id'), int(device_info.get('dp', 1))
    try:
        with open(DEVICES_FILE, 'r') as f: devices = json.load(f)
        device = next((d for d in devices if d['id'] == dev_id), None)
        if not device: return jsonify({'status': 'error', 'message': 'Credentials missing inside registry'}), 404
        if action == 'trickle':
            threading.Thread(target=execute_trickle_pulse, args=(dev_id, dp), daemon=True).start()
            return jsonify({'status': 'success', 'message': 'Pulse command broadcasted.'})
        dev = tinytuya.OutletDevice(dev_id, device['ip'], device['key'])
        dev.set_version(float(device.get('version', 3.3)))
        dev.set_status((action == 'on'), dp)
        return jsonify({'status': 'success', 'message': f'Switch toggled {action.upper()}'})
    except Exception as e: return jsonify({'status': 'error', 'message': str(e)}), 500

CCTV_ALARM_CONFIG_FILE = os.path.join(BASE_DIR, 'config/cctv_alarm.json')
_cctv_alarm_mgr = None
def _cctv_clip_telegram():
    """Bot token + current chat id for NAS clip uploads (follows supergroup migration)."""
    token, cid = get_cctv_telegram_config()
    token, cid = (token or "").strip(), (cid or "").strip()
    cid = _MIGRATED_TELEGRAM_CHAT_IDS.get(cid, cid)
    if not (_is_env_configured(token) and _is_env_configured(cid)):
        return None
    return token, cid


CCTV_CLIPS = cctv_clip.ClipRecorder(telegram_fn=lambda: _cctv_clip_telegram())  # alarm clips on the NAS
# All cameras record during earthquake/fire alarms, until 3 min after the siren ends.
def _cctv_emergency_telegram(kind):
    """Short clips go to Telegram only if Telegram is ticked for that alert (Alerts tab)."""
    alert = "earthquake" if kind == "earthquake" else "fire"
    if not route.settings().get(alert, {}).get("telegram"):
        return None
    return _cctv_clip_telegram()


CCTV_EMERGENCY = cctv_emergency.EmergencyRecorder(is_active=lambda: IS_EARTHQUAKE_RUNNING,
                                                  telegram_fn=_cctv_emergency_telegram)


def prewarm_cctv_tts_phrases(phrases, voice=None):
    settings = load_alert_settings()
    selected_voice = tts_engine.resolve_voice(voice or settings.get("tts_voice"))
    selected_rate = tts_engine.resolve_rate(settings.get("tts_rate"))
    tts_engine.prewarm_phrases_async(phrases, selected_voice, TTS_CACHE_DIR, rate=selected_rate)


def get_cctv_alarm_manager():
    global _cctv_alarm_mgr
    if _cctv_alarm_mgr is None:
        _cctv_alarm_mgr = cctv_alarm.CctvAlarmManager(
            config_path=CCTV_ALARM_CONFIG_FILE,
            say_fn=say,
            pushover_fn=send_cctv_pushover,
            telegram_fn=send_telegram_notification,
            ntfy_fn=send_ntfy_cctv,
            channels_status_fn=get_cctv_channel_status,
            async_dispatch=True,
            prewarm_fn=prewarm_cctv_tts_phrases,
            clip_fn=CCTV_CLIPS.request,
        )
    return _cctv_alarm_mgr


def _cctv_known_cameras():
    """The home cameras (alarm list, with their names there) plus those at another place."""
    return {**get_cctv_alarm_manager()._config.get('cameras', {}), **cctv_cameras.remote_cameras()}


def _cctv_live_cameras():
    """Known cameras without the Tapo while it is at the 3D printer."""
    return {cid: cam for cid, cam in _cctv_known_cameras().items() if cctv_cameras.in_use(cid)}


def _sync_emergency_cams():
    # a list in .env wins
    listed = os.environ.get("CCTV_EMERGENCY_CAMS", "").strip()
    cams = cctv_emergency._env_cams(os.environ) if listed else cctv_cameras.ids()
    CCTV_EMERGENCY.cams = [c for c in cams if cctv_cameras.in_use(c) and not cctv_cameras.is_remote(c)]


def _cctv_cameras_changed():
    _sync_emergency_cams()
    get_cctv_alarm_manager().reload_cameras()


_sync_emergency_cams()
# Add, remove and reorder cameras (Settings → CCTV). See cctv_cameras_admin.py.
cctv_cameras_admin.setup(app, lambda: get_cctv_alarm_manager()._config.get('cameras', {}), _cctv_cameras_changed,
                         timelapse_busy=lambda: CAM3D_TIMELAPSE.busy())


@app.route('/api/cctv_frame/<cam_id>', methods=['GET'])
def api_cctv_frame(cam_id):
    """One live JPEG from NAS go2rtc. Used as a no-tap preview while iOS blocks video autoplay."""
    if session.get('user_role') not in ['admin', 'member']:
        return jsonify({'status': 'error', 'message': 'Unauthorized'}), 401
    if not re.fullmatch(r'cam_\d{1,4}', cam_id or ''):
        return jsonify({'status': 'error', 'message': 'Bad camera id'}), 400
    if not cctv_cameras.in_use(cam_id):
        return jsonify({'status': 'error', 'message': 'This camera is at the 3D printer'}), 409
    streams_url = os.environ.get("GO2RTC_STREAMS_URL", "http://10.0.100.5:1984/api/streams")
    base_url = streams_url.rsplit("/api/", 1)[0] if "/api/" in streams_url else "http://10.0.100.5:1984"
    try:
        resp = requests.get(f"{base_url}/api/frame.jpeg", params={"src": f"{cam_id}_low"}, timeout=5)
    except Exception as exc:
        return jsonify({'status': 'error', 'message': type(exc).__name__}), 504
    if not (resp.ok and resp.content.startswith(b"\xff\xd8")):
        return jsonify({'status': 'error', 'message': f'HTTP {resp.status_code}'}), 502
    out = Response(resp.content, mimetype='image/jpeg')
    out.headers['Cache-Control'] = 'no-store'
    return out


@app.route('/api/cctv_alarm/status', methods=['GET'])
def api_cctv_alarm_status():
    if session.get('user_role') not in ['admin', 'member']:
        return jsonify({'status': 'error', 'message': 'Unauthorized'}), 401
    is_admin = (session.get('user_role') == 'admin')
    data = cctv_alarm.status_for_role(get_cctv_alarm_manager().get_status(), is_admin)
    return jsonify(data)


@app.route('/api/cctv_alarm/arm', methods=['POST'])
def api_cctv_alarm_arm():
    if session.get('user_role') != 'admin':
        return jsonify({'status': 'error', 'message': 'Admin authorization required'}), 403
    payload = request.get_json(silent=True) or {}
    mode = str(payload.get('mode') or '').strip().lower()
    if mode not in cctv_alarm.VALID_MODES:
        return jsonify({'status': 'error', 'message': 'Invalid mode'}), 400
    status = cctv_alarm.status_for_role(get_cctv_alarm_manager().set_mode(mode), True)
    return jsonify({'status': 'success', 'data': status})


@app.route('/api/cctv_alarm/config', methods=['POST'])
def api_cctv_alarm_config():
    if session.get('user_role') != 'admin':
        return jsonify({'status': 'error', 'message': 'Admin authorization required'}), 403
    payload = request.get_json(silent=True) or {}
    status = get_cctv_alarm_manager().update_config(payload)
    status['is_admin'] = True
    return jsonify({'status': 'success', 'data': status})


@app.route('/api/cctv_alarm/test', methods=['POST'])
def api_cctv_alarm_test():
    if session.get('user_role') != 'admin':
        return jsonify({'status': 'error', 'message': 'Admin authorization required'}), 403
    payload = request.get_json(silent=True) or {}
    method = str(payload.get('method') or 'tts').strip().lower()
    try:
        text = get_cctv_alarm_manager().trigger_test(
            cam_id=payload.get('cam_id'),
            method=method,
            voice_override=payload.get('tts_voice'),
            template_override=payload.get('tts_template'),
        )
        return jsonify({'status': 'success', 'method': method, 'message': text})
    except (ValueError, RuntimeError) as exc:
        return jsonify({'status': 'error', 'message': str(exc)}), 400
    except Exception as exc:
        logger.exception("[CCTV-ALARM] Test trigger error")
        return jsonify({'status': 'error', 'message': f'{type(exc).__name__}: {exc}'}), 500

@app.route('/api/speak', methods=['POST'])
def manual_speak():
    payload = request.get_json(silent=True) or {}
    text = (payload.get('text') or '').strip()
    voice = payload.get('voice')
    rate = payload.get('rate')
    if text:
        effect = monster_voice.wanted(payload)
        if effect and not monster_voice.available():
            return jsonify({"status": "error", "message": "Voice effects are not available on this server."}), 503
        say(text, use_tts_volume=True, voice=voice, rate=rate, effect=effect)
        return jsonify({"status": "success", "message": "Speaking..."}), 200
    return jsonify({"status": "error", "message": "No text provided"}), 400

# ==============================================================================
# 9. POWER MONITORING GLOBALS
# ==============================================================================

POWER_LOG_FILE = os.path.join(BASE_DIR, 'tuya/power_history.json')
POWER_MAX_LOG_LINES = 1440
ENABLE_CLOUD_API = False
power_state = {
    "total_w": 0.0,
    "meters": {}, 
    "thread_running": False
}

def scan_for_power_meters():
    try:
        with open(DEVICES_FILE, 'r') as f:
            devices = json.load(f)
        
        found_meters = {}
        for d in devices:
            if not d.get('ip') or not d.get('key'): continue
            
            mapping = d.get('mapping', {})
            status_list = d.get('status', [])
            
            power_codes = ['cur_power', 'power', 'add_ele', 'phase_a', 'cur_current', 'cur_voltage', 'forward_energy_total']
            has_power_mapping = any(v.get('code') in power_codes for k, v in mapping.items())
            has_power_status = any(s.get('code') in power_codes for s in status_list)
            
            if has_power_mapping or has_power_status:
                found_meters[d['id']] = {
                    "name": d.get('name', 'Unknown Plug'),
                    "ip": d.get('ip'),
                    "key": d.get('key'),
                    "version": d.get('version', 3.3),
                    "category": d.get('category', ''),
                    "w": 0.0, "v": 0.0, "c": 0.0,
                    "online": False
                }
        
        power_state["meters"] = found_meters
        return len(found_meters)
    except Exception as e:
        print(f"Error scanning meters: {e}")
        return 0

def power_polling_thread():
    global power_state
    if power_state.get("thread_running"): return
    power_state["thread_running"] = True
    
    scan_for_power_meters()
    last_log_time = 0
    last_cloud_poll = 0
    
    cloud = None
    if ENABLE_CLOUD_API:
        try:
            cloud = tinytuya.Cloud(
                apiRegion="us", 
                apiKey=os.environ.get("TUYA_API_KEY"), 
                apiSecret=os.environ.get("TUYA_API_SECRET")
            )
        except Exception as e:
            print(f"[POWER] Cloud init failed: {e}", flush=True)

    while True:
        current_total = 0.0
        now = time.time()
        
        poll_cloud = (now - last_cloud_poll >= 60)
        if poll_cloud: last_cloud_poll = now
        
        for dev_id, meter in power_state["meters"].items():
            force_cloud = meter.get('use_cloud', False) or meter.get('name') == 'Bedroom WiFi Breaker'
            
            try:
                if ENABLE_CLOUD_API and force_cloud and cloud:
                    if poll_cloud:
                        status = cloud.getstatus(dev_id)
                        if status and 'result' in status:
                            meter["online"] = True
                            dps = {item['code']: item['value'] for item in status['result']}
                            
                            if 'phase_a' in dps and isinstance(dps['phase_a'], str):
                                raw = base64.b64decode(dps['phase_a'] + "===")
                                if len(raw) >= 8:
                                    meter["v"] = int.from_bytes(raw[0:2], 'big') / 10.0
                                    meter["c"] = int.from_bytes(raw[2:5], 'big') / 1000.0
                                    meter["w"] = float(int.from_bytes(raw[5:8], 'big'))
                                    
                            elif 'cur_power' in dps:
                                meter["w"] = float(dps['cur_power']) / 10.0
                                meter["v"] = float(dps.get('cur_voltage', 0)) / 10.0
                                meter["c"] = float(dps.get('cur_current', 0)) / 1000.0
                    
                    current_total += meter.get("w", 0.0)
                    continue 

                payload = None
                is_breaker = meter.get('category') == 'dlq' or 'Breaker' in meter.get('name', '')
                known_v = meter.get("version")
                versions_to_try = [float(known_v)] if known_v else [3.4, 3.3, 3.5, 3.1]
                
                for v in versions_to_try:
                    try:
                        dev = tinytuya.OutletDevice(dev_id, meter["ip"], meter["key"])
                        dev.set_version(v)
                        dev.set_socketTimeout(1)
                        if is_breaker:
                            dev.updatedps([6])
                        status = dev.status()
                        if status and 'dps' in status:
                            payload = status
                            meter["version"] = v
                            break
                    except Exception:
                        break
                
                if payload and 'dps' in payload:
                    meter["online"] = True
                    dps = {str(k): v for k, v in payload['dps'].items()}
                    
                    if '6' in dps and isinstance(dps['6'], str) and len(dps['6']) > 5:
                        try:
                            raw = base64.b64decode(dps['6'] + "===")
                            if len(raw) >= 8:
                                meter["v"] = int.from_bytes(raw[0:2], 'big') / 10.0
                                meter["c"] = int.from_bytes(raw[2:5], 'big') / 1000.0
                                meter["w"] = float(int.from_bytes(raw[5:8], 'big'))
                        except: pass
                    else:
                        def get_num(keys, div):
                            for k in keys:
                                if dps.get(k) is not None: return float(dps[k]) / div
                            return None
                        
                        w = get_num(['19', '103', '5'], 10.0)
                        v = get_num(['20', '101', '6'], 10.0)
                        c = get_num(['18', '102', '4'], 1000.0)
                        
                        if w is not None: meter["w"] = w
                        if v is not None: meter["v"] = v
                        if c is not None: meter["c"] = c

                    current_total += meter.get("w", 0.0)
                else:
                    meter["online"] = False

            except Exception as e:
                logger.error(f"[POWER] Meter polling error for device {dev_id}: {e}")
                meter["online"] = False

        power_state["total_w"] = round(current_total, 1)
        
        if time.time() - last_log_time >= 60:
            last_log_time = time.time()
            ts = datetime.now().strftime("%H:%M")
            entry = {
                "t": ts, 
                "total": power_state["total_w"], 
                "meters": {did: m["w"] for did, m in power_state["meters"].items()}
            }
            
            # Keep array in RAM
            if not hasattr(power_polling_thread, "ram_history"):
                try:
                    if os.path.exists(POWER_LOG_FILE) and os.path.getsize(POWER_LOG_FILE) > 0:
                        with open(POWER_LOG_FILE, 'r') as f:
                            power_polling_thread.ram_history = json.load(f)
                    else:
                        power_polling_thread.ram_history = []
                except Exception:
                    power_polling_thread.ram_history = []
            
            try:
                power_polling_thread.ram_history.append(entry)
                if len(power_polling_thread.ram_history) > 1440:
                    power_polling_thread.ram_history = power_polling_thread.ram_history[-1440:]
                    
                if not hasattr(power_polling_thread, "last_disk_flush"):
                    power_polling_thread.last_disk_flush = time.time()
                    
                if time.time() - power_polling_thread.last_disk_flush >= 172800:
                    power_polling_thread.last_disk_flush = time.time()
                    os.makedirs(os.path.dirname(POWER_LOG_FILE), exist_ok=True)
                    with open(POWER_LOG_FILE, 'w') as f:
                        json.dump(power_polling_thread.ram_history, f)
            except Exception as hist_err:
                logger.error(f"[POWER] History logging error: {hist_err}")
            
        time.sleep(10)

Thread(target=power_polling_thread, daemon=True).start()

# --- POWER HTTP ROUTES ---
@app.route('/power/live', methods=['GET'])
def power_live():
    meters = {i: {k: v for k, v in m.items() if k != "key"} for i, m in list(power_state["meters"].items())}
    return jsonify({**power_state, "meters": meters})

@app.route('/power/rescan', methods=['POST'])
def power_rescan():
    count = scan_for_power_meters()
    return jsonify({"status": "success", "message": f"Found {count} power meters."})

@app.route('/power/graph', methods=['GET'])
def power_graph():
    if hasattr(power_polling_thread, "ram_history") and power_polling_thread.ram_history:
        return jsonify(power_polling_thread.ram_history)
    if not os.path.exists(POWER_LOG_FILE): return jsonify([])
    try:
        with open(POWER_LOG_FILE, 'r') as f:
            return jsonify(json.load(f))
    except Exception:
        return jsonify([])

# ==============================================================================
# 10. OTHERS
# ==============================================================================

ISP_FILE = os.path.join(BASE_DIR, 'config/isp_status.json')

if not os.path.exists(ISP_FILE):
    with open(ISP_FILE, 'w') as f:
        json.dump({"PLDT": "offline", "DITO": "offline", "Converge": "offline"}, f)

@app.route('/api/isp_status', methods=['GET', 'POST'])
def update_isp():
    global alert_config
    active_isp = request.values.get('active')
    isp = request.values.get('isp')
    status = request.values.get('status')

    try:
        with open(ISP_FILE, 'r') as f:
            current_status = json.load(f)
    except Exception:
        current_status = {"PLDT": "offline", "DITO": "offline", "Converge": "offline"}

    def get_primary(st):
        if st.get("PLDT") == "online": return "PLDT"
        if st.get("Converge") == "online": return "Converge"
        if st.get("DITO") == "online": return "DITO"
        return None

    old_primary = get_primary(current_status)

    if active_isp:
        if active_isp.lower() == "none":
            for k in ["PLDT", "DITO", "Converge"]:
                current_status[k] = "offline"
            target_isp = old_primary or "Internet"
            action_status = "offline"
        else:
            valid_isps = {"pldt": "PLDT", "dito": "DITO", "converge": "Converge"}
            matched_key = valid_isps.get(active_isp.lower())
            if not matched_key:
                return jsonify({"status": "error", "message": f"Unknown ISP: {active_isp}"}), 400
            for k in ["PLDT", "DITO", "Converge"]:
                current_status[k] = "online" if k == matched_key else "offline"
            target_isp = matched_key
            action_status = "online"

    elif isp and status:
        isp = {"pldt": "PLDT", "dito": "DITO", "converge": "Converge"}.get(isp.lower())
        if not isp or not status.isalnum() or len(status) > 20:
            return jsonify({"status": "error", "message": "Unknown ISP or status"}), 400
        current_status[isp] = status
        target_isp = isp
        action_status = status
    else:
        return jsonify({"status": "error", "message": "Missing parameters"}), 400

    with open(ISP_FILE, 'w') as f:
        json.dump(current_status, f)

    new_primary = get_primary(current_status)

    notice = None
    if old_primary != new_primary:
        notice = {
            "DITO": "PLDT down, DITO is up. Speed is limited.",
            "Converge": "PLDT down, Converge is up. Speed is limited.",
            "PLDT": "PLDT restored. Full speed restored.",
            None: "All internet connections are offline.",
        }.get(new_primary)
    if notice:
        route.send("isp_failover", "Internet: " + (f"now on {new_primary}" if new_primary else "all lines down"),
                   notice, spoken=notice, link="https://opi.rmdonesa.com/#member-panel-tab",
                   priority=3 if new_primary == "PLDT" else 4)

    return jsonify({"status": "success", "active": new_primary, "data": current_status})

@app.route('/api/get_isp_status', methods=['GET'])
def get_isp():
    try:
        with open(ISP_FILE, 'r') as f:
            current_status = json.load(f)
        return jsonify({"status": "success", "data": current_status})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500
        
# ==============================================================================
# BUNDLED TELEMETRY GLANCE ENDPOINT (Consolidates Member & Live Telemetry)
# ==============================================================================
@app.route('/api/glance', methods=['GET'])
def get_dashboard_glance():
    # 1. ISP Status
    try:
        with open(ISP_FILE, 'r') as f:
            isp_data = json.load(f)
    except Exception:
        isp_data = {"PLDT": "offline", "DITO": "offline", "Converge": "offline"}

    # 2-3. DITO usage and PLDT netwatch: a router login takes 1-2 s, so it runs in the
    # background and solar never waits for it. The page asks again soon while one is pending.
    dito_payload = _cached_or_refresh('dito_telemetry', get_dito_telemetry)
    icmp_payload = _cached_or_refresh('pldt_icmp', get_pldt_icmp)

    # 4. Plain-English Solar & Battery Load Forecast
    power_advice = {}
    try:
        power_advice = solar_load_advisor.build_load_advice(solar_live_data, solar_health.get_store())
    except Exception as e:
        logger.error(f"[GLANCE ADVICE] Error: {e}")

    return jsonify({
        "status": "success",
        "solar": solar_live_data,
        "power_advice": power_advice,
        "isp": isp_data,
        "dito": dito_payload or {},
        "icmp": icmp_payload or {},
        "pending": dito_payload is None or icmp_payload is None,
        "emergency_running": bool(globals().get("IS_EARTHQUAKE_RUNNING", False))
    })
        
# ==============================================================================
# 11. DITO TELEMETRY & PERSISTENT ROLLING DATA ENGINE
# ==============================================================================

DITO_DATA_DIR = os.path.join(BASE_DIR, "data/dito")
DITO_SETTINGS_FILE = os.path.join(BASE_DIR, "config/dito_settings.json")
os.makedirs(DITO_DATA_DIR, exist_ok=True)

dito_lock = threading.Lock()
dito_session_baseline_bytes = None
dito_last_hw_bytes = None

def load_dito_settings():
    if os.path.exists(DITO_SETTINGS_FILE):
        try:
            with open(DITO_SETTINGS_FILE, 'r') as f:
                return json.load(f)
        except Exception:
            pass
    return {
        "allocation_mb": 10240.0,
        "start_date": "2026-09-01",
        "start_hour": 0
    }

def save_dito_settings(cfg):
    try:
        with open(DITO_SETTINGS_FILE, 'w') as f:
            json.dump(cfg, f, indent=4)
        return True
    except Exception as e:
        logger.error(f"[DITO SETTINGS] Save error: {e}")
        return False

def get_dito_yearly_file(year=None):
    if not year:
        year = datetime.now().year
    return os.path.join(DITO_DATA_DIR, f"dito_usage_{year}.json")

def load_dito_history(year=None):
    filepath = get_dito_yearly_file(year)
    if os.path.exists(filepath):
        try:
            with open(filepath, 'r') as f:
                return json.load(f)
        except Exception:
            return []
    return []

def append_dito_hourly_delta(delta_bytes):
    if delta_bytes <= 0:
        return
    now = datetime.now()
    filepath = get_dito_yearly_file(now.year)
    history = load_dito_history(now.year)
    
    current_hour_str = now.strftime("%Y-%m-%d %H:00")
    delta_mb = round(delta_bytes / (1024 * 1024), 2)
    
    if history and history[-1].get("hour") == current_hour_str:
        history[-1]["mb"] = round(history[-1].get("mb", 0.0) + delta_mb, 2)
    else:
        history.append({
            "hour": current_hour_str,
            "mb": delta_mb
        })
        
    try:
        with open(filepath, 'w') as f:
            json.dump(history, f, indent=2)
    except Exception as e:
        logger.error(f"[DITO LEDGER] Write failed: {e}")

def get_dito_hw_bytes():
    api = None
    try:
        api = get_api("home")
        all_ifaces = list(api('/interface/print'))
        
        target_iface = None
        for i in all_ifaces:
            name = str(i.get('name', '')).lower()
            if 'ether2-isp2-dito' in name or 'dito' in name:
                target_iface = i
                break
                
        if target_iface:
            rx = int(target_iface.get('rx-byte') or target_iface.get('rx-bytes') or 0)
            tx = int(target_iface.get('tx-byte') or target_iface.get('tx-bytes') or 0)
            
            if rx == 0 and tx == 0:
                try:
                    mon = list(api('/interface/monitor-traffic', interface=target_iface.get('name'), once=True))
                    if mon:
                        rx = int(mon[0].get('rx-bits-per-second', 0)) // 8
                        tx = int(mon[0].get('tx-bits-per-second', 0)) // 8
                except Exception:
                    pass

            return rx + tx
    except Exception as e:
        logger.error(f"[DITO HW] MikroTik interface query failed: {e}")
    finally:
        if api:
            try: api.close()
            except Exception: pass
    return None

def sync_dito_usage_delta():
    """Calculates hardware delta bytes, handles router reboot rollbacks, and logs to JSON."""
    global dito_last_hw_bytes
    with dito_lock:
        current_hw = get_dito_hw_bytes()
        if current_hw is None or current_hw <= 0:
            return 0
            
        delta = 0
        if dito_last_hw_bytes is not None:
            if current_hw >= dito_last_hw_bytes:
                delta = current_hw - dito_last_hw_bytes
            else:
                # Router reboot detected: counter restarted from 0
                delta = current_hw
            if delta > 0:
                append_dito_hourly_delta(delta)
        else:
            # Check existing history. If empty, count the current live counter so far
            history = load_dito_history(datetime.now().year)
            if not history:
                # First ever run: log the active counter as the baseline usage
                append_dito_hourly_delta(current_hw)
            dito_last_hw_bytes = current_hw
            return 0
                
        dito_last_hw_bytes = current_hw
        return delta

def dito_hourly_sync_daemon():
    while True:
        try:
            if os.path.exists(ISP_FILE):
                with open(ISP_FILE, 'r') as f:
                    st = json.load(f)
                if st.get("DITO") == "online":
                    sync_dito_usage_delta()
        except Exception as e:
            logger.error(f"[DITO SYNC DAEMON] Error: {e}")
        time.sleep(60)

Thread(target=dito_hourly_sync_daemon, daemon=True).start()

@app.route('/api/dito/settings', methods=['GET', 'POST'])
def handle_dito_settings():
    if request.method == 'POST':
        if session.get('user_role') != 'admin':
            return jsonify({'status': 'error', 'message': 'Admin authorization required'}), 403
        data = request.get_json(silent=True) or {}
        cfg = {
            "allocation_mb": float(data.get("allocation_mb", 10240)),
            "start_date": str(data.get("start_date", datetime.now().strftime("%Y-%m-%d"))),
            "start_hour": int(data.get("start_hour", 0))
        }
        if save_dito_settings(cfg):
            _cache_invalidate('dito_telemetry')
            return jsonify({"status": "success", "message": "DITO budget updated."})
        return jsonify({"status": "error", "message": "Failed to save settings."}), 500
    return jsonify(load_dito_settings())

@app.route('/api/dito/telemetry', methods=['GET'])
def get_dito_telemetry():
    cached = _cache_get('dito_telemetry')
    if cached is not None:
        return jsonify(cached)
    cfg = load_dito_settings()
    now = datetime.now()
    
    # Always pull the latest hardware delta on every API call (UI poll or browser refresh)
    try:
        sync_dito_usage_delta()
    except Exception as e:
        logger.error(f"[DITO TELEMETRY SYNC] Error: {e}")

    start_dt_str = f"{cfg.get('start_date', '2026-01-01')} {int(cfg.get('start_hour', 0)):02d}:00"
    try:
        start_dt = datetime.strptime(start_dt_str, "%Y-%m-%d %H:%M")
    except Exception:
        start_dt = datetime(now.year, 1, 1, 0, 0)

    # Multi-year history loading
    history = []
    if start_dt.year < now.year:
        for y in range(start_dt.year, now.year + 1):
            history.extend(load_dito_history(y))
    else:
        history = load_dito_history(now.year)

    total_used_since_budget_mb = 0.0
    today_prefix = now.strftime("%Y-%m-%d")
    today_used_mb = 0.0

    for item in history:
        h_str = item.get("hour", "")
        mb_val = float(item.get("mb", 0.0))
        try:
            item_dt = datetime.strptime(h_str, "%Y-%m-%d %H:%M")
            if item_dt >= start_dt:
                total_used_since_budget_mb += mb_val
        except Exception:
            pass

        if h_str.startswith(today_prefix):
            today_used_mb += mb_val

    alloc_mb = float(cfg.get("allocation_mb", 0.0))
    data_left_mb = max(0.0, alloc_mb - total_used_since_budget_mb)

    def format_size(mb):
        if mb >= 1024:
            return f"{mb / 1024:.2f} GB"
        return f"{mb:.1f} MB"

    payload = {
        "status": "success",
        "data_left": format_size(data_left_mb),
        "data_left_mb": round(data_left_mb, 1),
        "today_usage": format_size(today_used_mb),
        "today_usage_mb": round(today_used_mb, 1),
        "total_consumed_mb": round(total_used_since_budget_mb, 1),
        "allocation_formatted": format_size(alloc_mb)
    }
    return jsonify(_cache_set('dito_telemetry', payload, 20))

def dito_reminder_thread():
    global dito_session_baseline_bytes, dito_last_hw_bytes
    
    while True:
        try:
            if os.path.exists(ISP_FILE):
                with open(ISP_FILE, 'r') as f:
                    st = json.load(f)
                
                is_dito_active = (st.get("DITO") == "online" and st.get("PLDT") != "online" and st.get("Converge") != "online")
                
                if is_dito_active:
                    curr_hw = get_dito_hw_bytes()
                    if curr_hw is not None:
                        if dito_session_baseline_bytes is None:
                            dito_session_baseline_bytes = curr_hw
                            sync_dito_usage_delta()
                        else:
                            sync_dito_usage_delta()
                        
                        if curr_hw >= dito_session_baseline_bytes:
                            session_bytes = curr_hw - dito_session_baseline_bytes
                        else:
                            session_bytes = curr_hw
                            
                        mb = session_bytes / (1024 * 1024)
                        gb = session_bytes / (1024 * 1024 * 1024)
                        
                        today_prefix = datetime.now().strftime("%Y-%m-%d")
                        history = load_dito_history(datetime.now().year)
                        today_mb = sum(float(item.get("mb", 0.0)) for item in history if item.get("hour", "").startswith(today_prefix))

                        if mb < 1.0 and today_mb > 1.0:
                            if today_mb >= 1024:
                                usage_str = f"Today's total usage is {today_mb/1024:.2f} gigabytes."
                            else:
                                usage_str = f"Today's total usage is {int(today_mb)} megabytes."
                        elif gb >= 1.0:
                            usage_str = f"Consumed {gb:.2f} gigabytes this session."
                        else:
                            usage_str = f"Consumed {int(mb)} megabytes this session."
                            
                        say(f"Connection speed is limited. PLDT is down, running DITO. {usage_str}")
                    else:
                        say("Connection speed is limited. PLDT is down, running DITO.")
                        
                    for _ in range(240):
                        time.sleep(5)
                        try:
                            if os.path.exists(ISP_FILE):
                                with open(ISP_FILE, 'r') as check_f:
                                    check_st = json.load(check_f)
                                if check_st.get("DITO") != "online" or check_st.get("PLDT") == "online" or check_st.get("Converge") == "online":
                                    break
                        except Exception:
                            pass
                    continue
                else:
                    dito_session_baseline_bytes = None
        except Exception as e:
            logger.error(f"[DITO REMINDER] Thread error: {e}")
        time.sleep(10)

@app.route('/api/pldt_icmp', methods=['GET'])
def get_pldt_icmp():
    cached = _cache_get('pldt_icmp')
    if cached is not None:
        return jsonify(cached)
    api = None
    try:
        api = get_api("home")
        raw_probes = list(api('/tool/netwatch/print'))
        
        p = next((item for item in raw_probes if item.get('host') == '1.1.1.1' or 'PLDT' in item.get('comment', '')), None)

        if p:
            def clean_ros_time(val):
                if val is None:
                    return "-- ms"
                s = str(val).strip().lower()
                if not s or s == "none":
                    return "-- ms"
                
                ms = 0.0
                has_match = False
                
                m_sec = re.search(r'(\d+(?:\.\d+)?)\s*s', s)
                m_ms = re.search(r'(\d+(?:\.\d+)?)\s*ms', s)
                m_us = re.search(r'(\d+(?:\.\d+)?)\s*us', s)
                
                if m_sec and 'ms' not in s[:m_sec.end()]:
                    ms += float(m_sec.group(1)) * 1000.0
                    has_match = True
                if m_ms:
                    ms += float(m_ms.group(1))
                    has_match = True
                if m_us:
                    ms += float(m_us.group(1)) / 1000.0
                    has_match = True
                    
                if not has_match:
                    try:
                        ms = float(re.sub(r'[^\d.]', '', s))
                    except ValueError:
                        return s
                return f"{ms:.1f} ms"

            raw_loss = str(p.get('loss-percent', '0')).replace('%', '').strip()
            try:
                loss_val = float(raw_loss)
                loss_str = f"{loss_val:.0f}%" if loss_val.is_integer() else f"{loss_val:.1f}%"
            except ValueError:
                loss_str = "0%"

            payload = {
                "status": "success",
                "netwatch_status": p.get("status", "unknown"),
                "rtt_avg": clean_ros_time(p.get("rtt-avg")),
                "rtt_jitter": clean_ros_time(p.get("rtt-jitter")),
                "loss_percent": loss_str,
                "since": str(p.get("since", "N/A"))
            }
            return jsonify(_cache_set('pldt_icmp', payload, 10))
        return jsonify({"status": "error", "message": "PLDT probe not found"}), 404
    except Exception as e:
        logger.error(f"[NETWATCH ICMP] API read error: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500
    finally:
        if api:
            try: api.close()
            except Exception: pass


# --- MIKROTIK MAIN-HOTSPOT IOT ENROLLMENT ---

IOT_OUI_VENDORS = {
    "24:0A:C4": "Espressif", "30:AE:A4": "Espressif", "3C:71:BF": "Espressif",
    "4C:11:AE": "Espressif", "5C:CF:7F": "Espressif", "60:01:94": "Espressif",
    "68:C6:3A": "Espressif", "84:0D:8E": "Espressif", "84:CC:A8": "Espressif",
    "84:F3:EB": "Espressif", "94:B9:7E": "Espressif", "A4:CF:12": "Espressif",
    "AC:67:B2": "Espressif", "B4:E6:2D": "Espressif", "BC:DD:C2": "Espressif",
    "C4:4F:33": "Espressif", "CC:50:E3": "Espressif", "D8:A0:1D": "Espressif",
    "DC:4F:22": "Espressif", "EC:FA:BC": "Espressif", "F4:CF:A2": "Espressif",
    "08:3A:F2": "Espressif", "10:52:1C": "Espressif", "34:86:5D": "Espressif",
    "40:F5:20": "Espressif", "48:3F:DA": "Espressif", "54:43:B2": "Espressif",
    "70:03:9F": "Espressif", "7C:9E:BD": "Espressif", "98:CD:AC": "Espressif",
    "A0:20:A6": "Espressif", "C8:2B:96": "Espressif", "E8:DB:84": "Espressif",
    "10:D5:61": "Tuya", "18:69:D8": "Tuya", "38:1F:8D": "Tuya",
    "50:8A:06": "Tuya", "68:57:2D": "Tuya", "70:89:76": "Tuya",
    "84:E3:42": "Tuya", "D8:1F:12": "Tuya", "DC:23:4D": "Tuya",
    "1C:90:FF": "Tuya", "44:23:7C": "Tuya", "D4:A6:51": "Tuya",
    "00:0E:C6": "Beken", "38:D2:69": "Beken", "54:2A:1B": "Beken",
    "88:57:1D": "Beken", "B0:F8:93": "Beken", "C8:47:8C": "Beken",
    "00:E0:4C": "Realtek", "20:0D:B0": "Realtek", "48:8A:D2": "Realtek",
    "50:2B:73": "Realtek", "74:DA:38": "Realtek", "80:1F:02": "Realtek",
    "24:DF:A7": "Broadlink", "34:EA:34": "Broadlink", "78:0F:77": "Broadlink",
    "B4:43:0D": "Broadlink", "C8:F7:42": "Broadlink",
    "8C:AA:B5": "Shelly", "34:94:54": "Shelly",
    "00:0C:43": "MediaTek", "7C:DD:90": "MediaTek", "9C:65:F9": "MediaTek",
    "AC:CF:23": "Hi-Flying", "D8:B0:4C": "Hi-Flying",
    "D8:F1:5B": "Sonoff/ITEAD"
}

IOT_HOSTNAME_HINTS = ("esp_", "espressif", "tuya", "bk7231", "shelly", "sonoff", "tasmota", "smart", "plug", "switch", "bulb", "wlan0", "lwip")
ENROLL_SCAN_DURATION_SEC = 300  # 5-minute window so user can switch apps comfortably

iot_enroll_session = {
    "active": False,
    "scan_started_at": 0.0,
    "scan_ends_at": 0.0,
    "scan_started_clock": "",
    "baseline_macs": set(),
    "known_macs": set(),
    "first_seen": {}
}

def _normalize_mac(mac_str):
    return str(mac_str or "").strip().upper()

def _is_globally_unique_mac(mac_str):
    clean = _normalize_mac(mac_str).replace(":", "").replace("-", "")
    if len(clean) != 12:
        return False
    return clean[1] in {"0", "4", "8", "C"}

def _classify_iot_vendor(mac_str, hostname=""):
    mac_up = _normalize_mac(mac_str)
    oui = mac_up[:8]
    vendor = IOT_OUI_VENDORS.get(oui)
    if vendor:
        return True, vendor
    hn_low = str(hostname or "").strip().lower()
    if hn_low and any(h in hn_low for h in IOT_HOSTNAME_HINTS):
        return True, "IoT Hostname"
    return False, "Generic Device"

def _ros_time_to_seconds(t_str):
    try:
        part = str(t_str or "").strip().split()[-1]
        hms = [int(x) for x in part.split(":")]
        if len(hms) == 3:
            return hms[0] * 3600 + hms[1] * 60 + hms[2]
    except Exception:
        pass
    return None

ENROLL_STATE_FILE = "/tmp/iot_enroll_state.json"

def _save_enroll_disk_state():
    try:
        payload = {
            "active": bool(iot_enroll_session.get("active")),
            "scan_started_at": float(iot_enroll_session.get("scan_started_at", 0)),
            "scan_ends_at": float(iot_enroll_session.get("scan_ends_at", 0)),
            "scan_started_clock": str(iot_enroll_session.get("scan_started_clock", "")),
            "baseline_macs": list(iot_enroll_session.get("baseline_macs", set())),
            "known_macs": list(iot_enroll_session.get("known_macs", set())),
            "first_seen": iot_enroll_session.get("first_seen", {})
        }
        with open(ENROLL_STATE_FILE, "w") as sf:
            json.dump(payload, sf)
    except Exception as e:
        logger.debug(f"Failed saving enroll disk state: {e}")

def _load_enroll_disk_state():
    try:
        if os.path.exists(ENROLL_STATE_FILE):
            with open(ENROLL_STATE_FILE, "r") as sf:
                d = json.load(sf)
            iot_enroll_session["active"] = bool(d.get("active"))
            iot_enroll_session["scan_started_at"] = float(d.get("scan_started_at", 0))
            iot_enroll_session["scan_ends_at"] = float(d.get("scan_ends_at", 0))
            iot_enroll_session["scan_started_clock"] = str(d.get("scan_started_clock", ""))
            iot_enroll_session["baseline_macs"] = set(d.get("baseline_macs", []))
            iot_enroll_session["known_macs"] = set(d.get("known_macs", []))
            iot_enroll_session["first_seen"] = d.get("first_seen", {})
    except Exception as e:
        logger.debug(f"Failed loading enroll disk state: {e}")

_load_enroll_disk_state()

def _sync_mt_enroll_globals(api, status_code=None, start_ts=None, end_ts=None):
    """
    Sets true RouterOS :global variables visible in System -> Scripts -> Environment:
      enrollstatus: "0" (standby), "1" (ongoing), "2" (complete)
      startenroll:  start timestamp (HH:MM:SS)
      endenroll:    end timestamp (HH:MM:SS)
    """
    _save_enroll_disk_state()
    cmds = []
    if status_code is not None:
        cmds.append(f':global enrollstatus "{status_code}";')
    if start_ts is not None:
        s_fmt = time.strftime("%H:%M:%S", time.localtime(float(start_ts))) if float(start_ts) > 0 else "0"
        cmds.append(f':global startenroll "{s_fmt}";')
    if end_ts is not None:
        e_fmt = time.strftime("%H:%M:%S", time.localtime(float(end_ts))) if float(end_ts) > 0 else "0"
        cmds.append(f':global endenroll "{e_fmt}";')
    if not cmds:
        return

    ros_cmd = " ".join(cmds)
    def _bg_ssh_sync(cmd_str):
        try:
            ssh = paramiko.SSHClient()
            ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            ssh.connect(MT_HOST, username=MT_USER, password=MT_PASS, timeout=3, banner_timeout=3, auth_timeout=3)
            stdin, stdout, stderr = ssh.exec_command(cmd_str, timeout=3)
            stdout.channel.settimeout(3.0)
            try:
                stdout.channel.recv_exit_status()
            except Exception:
                pass
            ssh.close()
        except Exception as e:
            logger.warning(f"SSH global var sync failed ({cmd_str}): {e}")

    threading.Thread(target=_bg_ssh_sync, args=(ros_cmd,), daemon=True).start()

def _read_mt_enroll_globals(api):
    _load_enroll_disk_state()
    try:
        env_list = list(api('/system/script/environment/print'))
        env_map = {str(e.get('name')): str(e.get('value', '')) for e in env_list}
        return {
            "enrollstatus": env_map.get("enrollstatus", "1" if iot_enroll_session.get("active") else "0"),
            "startenroll": iot_enroll_session.get("scan_started_at", 0.0),
            "endenroll": iot_enroll_session.get("scan_ends_at", 0.0)
        }
    except Exception:
        return {
            "enrollstatus": "1" if iot_enroll_session.get("active") else "0",
            "startenroll": iot_enroll_session.get("scan_started_at", 0.0),
            "endenroll": iot_enroll_session.get("scan_ends_at", 0.0)
        }

@app.route('/api/hotspot/status', methods=['GET'])
def hotspot_status():
    now = time.time()
    api = None
    try:
        api = get_api("home")
        mt_state = _read_mt_enroll_globals(api)
        mt_status = mt_state["enrollstatus"]
        mt_start = mt_state["startenroll"]
        mt_end = mt_state["endenroll"]

        # Recover ongoing scan from MikroTik globals if Flask restarted or user switched apps
        if mt_status == "1" and mt_end > now:
            if not iot_enroll_session.get("active"):
                iot_enroll_session["active"] = True
                iot_enroll_session["scan_started_at"] = mt_start or now
                iot_enroll_session["scan_ends_at"] = mt_end
        elif mt_status == "1" and mt_end > 0 and now >= mt_end:
            iot_enroll_session["active"] = False
            _sync_mt_enroll_globals(api, status_code="0", end_ts=now)
            mt_status = "0"
    except Exception:
        mt_status = "1" if iot_enroll_session.get("active") else "0"
        mt_start = iot_enroll_session.get("scan_started_at", 0)
        mt_end = iot_enroll_session.get("scan_ends_at", 0)
    finally:
        if api:
            try: api.close()
            except Exception: pass

    active = bool(iot_enroll_session.get("active"))
    if active and now >= iot_enroll_session.get("scan_ends_at", 0):
        iot_enroll_session["active"] = False
        active = False

    remaining = max(0, int(iot_enroll_session.get("scan_ends_at", 0) - now)) if active else 0
    return jsonify({
        "status": "success",
        "active": active,
        "enrollstatus": "1" if active else mt_status,
        "startenroll": int(iot_enroll_session.get("scan_started_at", 0) or mt_start),
        "endenroll": int(iot_enroll_session.get("scan_ends_at", 0) or mt_end),
        "seconds_remaining": remaining,
        "baseline_count": len(iot_enroll_session.get("baseline_macs", set()))
    })

@app.route('/api/hotspot/enroll/start', methods=['POST'])
def hotspot_enroll_start():
    api = None
    try:
        api = get_api("home")
        hosts = list(api('/ip/hotspot/host/print'))
        leases = list(api('/ip/dhcp-server/lease/print'))
        hs_users = list(api('/ip/hotspot/user/print'))
        ip_bindings = list(api('/ip/hotspot/ip-binding/print'))

        baseline_macs = set()
        for h in hosts:
            m = _normalize_mac(h.get('mac-address'))
            if m:
                baseline_macs.add(m)
        for l in leases:
            m = _normalize_mac(l.get('mac-address'))
            if m:
                baseline_macs.add(m)

        known_macs = set()
        for u in hs_users:
            m = _normalize_mac(u.get('mac-address') or u.get('name'))
            if m and ":" in m:
                known_macs.add(m)
        known_macs |= hotspot_enroll.bound_macs(ip_bindings, leases)

        ros_clock = ""
        try:
            clk = list(api('/system/clock/print'))
            if clk:
                ros_clock = str(clk[0].get('time', ''))
        except Exception:
            pass

        now = time.time()
        ends_at = now + ENROLL_SCAN_DURATION_SEC

        iot_enroll_session["active"] = True
        iot_enroll_session["scan_started_at"] = now
        iot_enroll_session["scan_ends_at"] = ends_at
        iot_enroll_session["scan_started_clock"] = ros_clock
        iot_enroll_session["baseline_macs"] = baseline_macs
        iot_enroll_session["known_macs"] = known_macs
        iot_enroll_session["first_seen"] = {}

        _sync_mt_enroll_globals(api, status_code="1", start_ts=now, end_ts=ends_at)

        return jsonify({
            "status": "scanning",
            "enrollstatus": "1",
            "startenroll": int(now),
            "endenroll": int(ends_at),
            "seconds_remaining": ENROLL_SCAN_DURATION_SEC,
            "baseline_count": len(baseline_macs),
            "known_count": len(known_macs)
        })
    except Exception as e:
        logger.error(f"Error starting Hotspot IoT enrollment scan: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500
    finally:
        if api:
            try: api.close()
            except Exception: pass

@app.route('/api/hotspot/enroll/stop', methods=['POST'])
def hotspot_enroll_stop():
    now = time.time()
    iot_enroll_session["active"] = False
    iot_enroll_session["scan_ends_at"] = 0.0
    iot_enroll_session["baseline_macs"] = set()
    iot_enroll_session["first_seen"] = {}
    _save_enroll_disk_state()
    _sync_mt_enroll_globals(None, status_code="0", end_ts=now)
    return jsonify({"status": "stopped", "enrollstatus": "0", "endenroll": int(now)})

@app.route('/api/hotspot/enroll/candidates', methods=['GET'])
def hotspot_enroll_candidates():
    now = time.time()
    api = None
    try:
        api = get_api("home")

        if not iot_enroll_session.get("active"):
            mt_state = _read_mt_enroll_globals(api)
            if mt_state["enrollstatus"] == "1" and mt_state["endenroll"] > now:
                iot_enroll_session["active"] = True
                iot_enroll_session["scan_started_at"] = mt_state["startenroll"] or now
                iot_enroll_session["scan_ends_at"] = mt_state["endenroll"]
            else:
                return jsonify({"status": "stopped", "enrollstatus": mt_state["enrollstatus"], "candidates": [], "filtered_devices": []})

        ends_at = iot_enroll_session.get("scan_ends_at", 0)
        if now >= ends_at:
            iot_enroll_session["active"] = False
            _sync_mt_enroll_globals(api, status_code="0", end_ts=now)
            return jsonify({"status": "timeout", "enrollstatus": "0", "candidates": [], "filtered_devices": []})

        hosts = list(api('/ip/hotspot/host/print'))
        leases = list(api('/ip/dhcp-server/lease/print'))
        logs = list(api('/log/print'))

        baseline_macs = iot_enroll_session.get("baseline_macs", set())
        known_macs = iot_enroll_session.get("known_macs", set())
        first_seen_map = iot_enroll_session.setdefault("first_seen", {})
        client_ip = request.remote_addr

        lease_by_mac = {}
        for l in leases:
            m = _normalize_mac(l.get('mac-address'))
            if m:
                lease_by_mac[m] = {
                    "ip": str(l.get('address') or l.get('active-address') or ""),
                    "hostname": str(l.get('host-name') or "").strip(),
                    "comment": str(l.get('comment') or "").strip(),
                    "status": str(l.get('status') or "").lower(),
                    "dynamic": l.get('dynamic', True)
                }

        start_sec = _ros_time_to_seconds(iot_enroll_session.get("scan_started_clock"))
        mac_login_seen = set()
        mac_regex = re.compile(r'([0-9A-Fa-f]{2}(?::[0-9A-Fa-f]{2}){5})')
        for entry in logs[-250:]:
            msg = str(entry.get('message', ''))
            msg_low = msg.lower()
            if 'trying to log in by mac' in msg_low or 'login failed' in msg_low:
                entry_sec = _ros_time_to_seconds(entry.get('time'))
                if start_sec is not None and entry_sec is not None:
                    diff = entry_sec - start_sec
                    if diff < -43200:
                        diff += 86400
                    if diff < -5:
                        continue
                match = mac_regex.search(msg)
                if match:
                    mac_login_seen.add(_normalize_mac(match.group(1)))

        candidates = []
        filtered_devices = []
        seen_in_pass = set()

        # Merge MACs from both /ip/hotspot/host and /ip/dhcp-server/lease so devices without captive redirect still appear
        all_records = []
        for h in hosts:
            m = _normalize_mac(h.get('mac-address'))
            if m:
                all_records.append((m, h))
        for m, l_info in lease_by_mac.items():
            all_records.append((m, {}))

        for mac, h in all_records:
            if not mac or mac in seen_in_pass:
                continue
            seen_in_pass.add(mac)

            auth = str(h.get('authorized', 'false')).lower() == 'true'
            bypassed = str(h.get('bypassed', 'false')).lower() == 'true'
            if auth or bypassed or mac in known_macs:
                continue

            lease_info = lease_by_mac.get(mac, {})
            ip_addr = lease_info.get("ip") or str(h.get('address') or h.get('to-address') or "")
            if not ip_addr or ip_addr == client_ip:
                continue

            hostname = lease_info.get("hostname") or lease_info.get("comment") or "Unknown Device"
            seen_login = mac in mac_login_seen
            iot_match, vendor_name = _classify_iot_vendor(mac, hostname)

            if mac not in first_seen_map:
                first_seen_map[mac] = now
            det_ts = first_seen_map[mac]
            detected_time_str = time.strftime("%I:%M:%S %p", time.localtime(det_ts))
            ago_sec = max(0, int(now - det_ts))

            is_uaa = _is_globally_unique_mac(mac)
            in_baseline = mac in baseline_macs

            item_obj = {
                "mac": mac,
                "ip": ip_addr,
                "hostname": hostname,
                "vendor": vendor_name,
                "iot_match": iot_match,
                "seen_login_attempt": seen_login,
                "detected_at": detected_time_str,
                "ago_seconds": ago_sec
            }

            if not in_baseline and is_uaa:
                candidates.append(item_obj)
            else:
                reasons = []
                if in_baseline:
                    reasons.append("Pre-existing Host")
                if not is_uaa:
                    reasons.append("Randomized MAC")
                item_obj["filter_reason"] = " • ".join(reasons)
                filtered_devices.append(item_obj)

        candidates.sort(key=lambda c: (not c["iot_match"], not c["seen_login_attempt"], -c["ago_seconds"]))
        filtered_devices.sort(key=lambda c: (not c["iot_match"], not _is_globally_unique_mac(c["mac"]), c["mac"]))

        return jsonify({
            "status": "scanning",
            "enrollstatus": "1",
            "startenroll": int(iot_enroll_session.get("scan_started_at", 0)),
            "endenroll": int(ends_at),
            "seconds_remaining": max(0, int(ends_at - now)),
            "candidates": candidates,
            "filtered_devices": filtered_devices
        })
    except Exception as e:
        logger.error(f"Error polling Hotspot IoT candidates: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500
    finally:
        if api:
            try: api.close()
            except Exception: pass

@app.route('/api/hotspot/enroll/confirm', methods=['POST'])
def hotspot_enroll_confirm():
    data = request.get_json(silent=True) or {}
    items = data.get("devices")
    if not items and data.get("mac"):
        items = [{"mac": data.get("mac"), "device_name": data.get("device_name") or data.get("comment") or "IoT Device"}]

    if not items:
        return jsonify({"status": "error", "message": "No device MAC provided."}), 400

    api = None
    enrolled_results = []
    try:
        api = get_api("home")
        for item in items:
            mac = _normalize_mac(item.get("mac"))
            if not re.fullmatch(r"([0-9A-F]{2}:){5}[0-9A-F]{2}", mac):
                return jsonify({"status": "error", "message": f"Bad MAC address: {mac or 'empty'}"}), 400
            result = hotspot_enroll.enroll_device(api, mac, item.get("device_name") or item.get("comment"))
            iot_enroll_session["known_macs"].add(mac)
            iot_enroll_session["baseline_macs"].add(mac)
            enrolled_results.append(result)

        now = time.time()
        iot_enroll_session["active"] = False
        iot_enroll_session["scan_ends_at"] = now
        _sync_mt_enroll_globals(api, status_code="2", end_ts=now)

        first = enrolled_results[0] if enrolled_results else {"mac": "", "ip": ""}
        return jsonify({
            "status": "enrolled",
            "enrollstatus": "2",
            "mac": first["mac"],
            "ip": first["ip"],
            "restart_needed": bool(first.get("restart_needed")),
            "enrolled": enrolled_results,
            "message": f"Enrolled {len(enrolled_results)} IoT device(s) on main Hotspot!"
        })
    except Exception as e:
        logger.error(f"Error confirming Hotspot IoT enrollment: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500
    finally:
        if api:
            try: api.close()
            except Exception: pass

@app.route('/api/get_guest_codes')
def proxy_wifi_codes():
    NAS_IP = os.environ.get("NAS_IP", "10.0.100.5")
    NAS_USER = os.environ.get("NAS_USER", "root")
    KEY_PATH = os.environ.get("NAS_SSH_KEY", "/home/orangepi/.ssh/id_rsa")
    FILE_PATH = "/mnt/cache_drive/appdata/rmdonesa_web/html//api/router_data.json"

    cmd = [
        "ssh", "-o", "StrictHostKeyChecking=no",
        "-i", KEY_PATH,
        f"{NAS_USER}@{NAS_IP}",
        f"cat {FILE_PATH}"
    ]

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            data = json.loads(result.stdout)
            return jsonify(data)
    except Exception as e:
        print(f"WIFI PROXY EXCEPTION: {e}")

    return jsonify({"router1": "Offline", "router2": "Offline", "router3": "Offline"})

# --- PUSHOVER & ESCALATION CONFIG ---
PUSHOVER_USER_KEY = os.environ.get("PUSHOVER_USER_KEY", "")
PUSHOVER_API_TOKEN = os.environ.get("PUSHOVER_API_TOKEN", "")

def _is_env_configured(value):
    val = str(value or "").strip()
    return bool(val) and not val.startswith("YOUR_") and val not in ("changeme", "change_me")

def send_pushover_notification(title, message, priority=0, sound="pushover"):
    if not _is_env_configured(PUSHOVER_USER_KEY) or not _is_env_configured(PUSHOVER_API_TOKEN):
        return False, "Set PUSHOVER_USER_KEY and PUSHOVER_API_TOKEN in .env"
    try:
        payload = {
            "token": PUSHOVER_API_TOKEN,
            "user": PUSHOVER_USER_KEY,
            "title": title,
            "message": message,
            "priority": priority,
            "sound": sound
        }
        resp = requests.post("https://api.pushover.net/1/messages.json", data=payload, timeout=5)
        if resp.ok:
            return True, "Sent"
        logger.error(f"[PUSHOVER] HTTP {resp.status_code}")
        return False, f"Pushover HTTP {resp.status_code}"
    except Exception as e:
        logger.error(f"[PUSHOVER] Failed to dispatch alert: {e}")
        return False, f"Pushover error: {type(e).__name__}"

def send_cctv_pushover(title, message, priority=1):
    return send_pushover_notification(title, message, priority=priority, sound="siren")

def get_cctv_telegram_config():
    token = (os.environ.get("CCTV_TELEGRAM_BOT_TOKEN") or os.environ.get("TELEGRAM_BOT_TOKEN") or "").strip()
    chat_id = (os.environ.get("CCTV_TELEGRAM_CHAT_ID") or os.environ.get("TELEGRAM_CHAT_ID") or "").strip()
    return token, chat_id

def get_cctv_channel_status():
    tg_token, tg_chat = get_cctv_telegram_config()
    return {
        "tts": True,
        "pushover": _is_env_configured(PUSHOVER_USER_KEY) and _is_env_configured(PUSHOVER_API_TOKEN),
        "telegram": _is_env_configured(tg_token) and _is_env_configured(tg_chat),
        "ntfy": ntfy.configured(),
    }

CCTV_LIVE_URL = "https://opi.rmdonesa.com/#cctv-tab"

def fetch_cctv_snapshot(cam_id):
    """Fetch a JPEG snapshot for `cam_id` from NAS go2rtc, with MediaMTX HLS fallback."""
    if not cam_id:
        return None
    streams_url = os.environ.get("GO2RTC_STREAMS_URL", "http://10.0.100.5:1984/api/streams")
    base_url = streams_url.rsplit("/api/", 1)[0] if "/api/" in streams_url else "http://10.0.100.5:1984"
    reasons = []
    # Allow enough time for go2rtc to cold-start an idle RTSP stream and decode the first keyframe
    attempts = (
        (f"{cam_id}_high", 10, True),
        (f"{cam_id}_low", 8, False),
        (cam_id, 6, False),
    )
    for src, t_sec, retry_once in attempts:
        for attempt in range(2 if retry_once else 1):
            try:
                resp = requests.get(f"{base_url}/api/frame.jpeg", params={"src": src}, timeout=t_sec)
                if resp.ok and resp.content.startswith(b"\xff\xd8") and len(resp.content) > 1000:
                    return resp.content
                reasons.append(f"{src}:HTTP{resp.status_code}")
            except Exception as exc:
                reasons.append(f"{src}:{type(exc).__name__}")
            if retry_once and attempt == 0:
                time.sleep(0.5)
    # Fallback: grab 1 frame from MediaMTX HLS stream via OpenCV
    for src in (f"{cam_id}_low", f"{cam_id}_high"):
        cap = None
        try:
            cap = cv2.VideoCapture(f"http://10.0.100.5:8888/{src}/index.m3u8", cv2.CAP_FFMPEG)
            ok, frame = cap.read()
            if ok and frame is not None:
                enc_ok, buf = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 82])
                if enc_ok:
                    return buf.tobytes()
            reasons.append(f"hls_{src}:empty")
        except Exception as exc:
            reasons.append(f"hls_{src}:{type(exc).__name__}")
        finally:
            if cap is not None:
                try:
                    cap.release()
                except Exception:
                    pass
    logger.warning("[CCTV-SNAP] Snapshot failed for %s (%s)", cam_id, ", ".join(reasons))
    return None

def _shrink_snapshot_for_telegram(jpeg_bytes, max_side=1280, quality=75, max_bytes=200_000):
    """Downscale/recompress a snapshot so it uploads fast on the Pi's slow uplink (~20 KB/s to Telegram)."""
    if not jpeg_bytes or len(jpeg_bytes) <= max_bytes:
        return jpeg_bytes
    try:
        img = cv2.imdecode(np.frombuffer(jpeg_bytes, dtype=np.uint8), cv2.IMREAD_COLOR)
        if img is None:
            return jpeg_bytes
        h, w = img.shape[:2]
        scale = min(1.0, max_side / float(max(h, w)))
        if scale < 1.0:
            img = cv2.resize(img, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)
        for q in (quality, 60):
            ok, buf = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, q])
            if ok and (len(buf) <= max_bytes or q == 60):
                return buf.tobytes()
    except Exception as exc:
        logger.warning("[CCTV-SNAP] Shrink failed (%s), sending original", type(exc).__name__)
    return jpeg_bytes

_MIGRATED_TELEGRAM_CHAT_IDS = {}

def _tg_extract_migrated_id(data):
    params = data.get("parameters") if isinstance(data, dict) else None
    new_id = params.get("migrate_to_chat_id") if isinstance(params, dict) else None
    return str(new_id).strip() if new_id is not None else ""

def send_ntfy_cctv(title, message, cam_id=None):
    """CCTV alert to phones, with a snapshot when the camera answers."""
    photo = None
    try:
        photo = _shrink_snapshot_for_telegram(fetch_cctv_snapshot(cam_id)) if cam_id else None
    except Exception as e:
        logger.warning("[NTFY] No snapshot for %s: %s", cam_id, type(e).__name__)
    link = f"https://opi.rmdonesa.com/?cam={cam_id}#cctv-tab" if cam_id else CCTV_LIVE_URL
    return ntfy.send("cctv", title, message, priority=4, click=link, photo=photo)

def send_telegram_notification(title, message, bot_token=None, chat_id=None, cam_id=None, link=None):
    """link: optional (url, button text) to use instead of the live camera button."""
    token, cid = get_cctv_telegram_config()
    token = (bot_token or token or "").strip()
    orig_cid = (chat_id or cid or "").strip()
    cid = _MIGRATED_TELEGRAM_CHAT_IDS.get(orig_cid, orig_cid)
    if not _is_env_configured(token) or not _is_env_configured(cid):
        return False, "Set TELEGRAM_BOT_TOKEN and CCTV_TELEGRAM_CHAT_ID (or TELEGRAM_CHAT_ID) in .env"

    target_url = f"https://opi.rmdonesa.com/?cam={cam_id}#cctv-tab" if cam_id else CCTV_LIVE_URL
    target_url, button = link or (target_url, "\U0001f4f9 Open Live Camera")
    body = f"\U0001f6a8 {title}\n{message}\n\n{target_url}"
    reply_markup = {
        "inline_keyboard": [[{"text": button, "url": target_url}]]
    }

    photo_bytes = _shrink_snapshot_for_telegram(fetch_cctv_snapshot(cam_id)) if cam_id else None
    if photo_bytes:
        for _ in range(2):
            try:
                resp = requests.post(
                    f"https://api.telegram.org/bot{token}/sendPhoto",
                    data={
                        "chat_id": cid,
                        "caption": body[:1024],
                        "disable_notification": False,
                        "reply_markup": json.dumps(reply_markup),
                    },
                    files={"photo": (f"{cam_id}.jpg", photo_bytes, "image/jpeg")},
                    timeout=(5, 25),
                )
                data = resp.json() if "json" in resp.headers.get("content-type", "") else {}
                if resp.ok and data.get("ok"):
                    return True, "Sent with snapshot"
                migrated = _tg_extract_migrated_id(data)
                if migrated and migrated != cid:
                    logger.warning("[TELEGRAM] Group upgraded to supergroup; auto-switching chat_id to %s", migrated)
                    _MIGRATED_TELEGRAM_CHAT_IDS[orig_cid] = migrated
                    cid = migrated
                    continue
                desc = data.get("description") or f"HTTP {resp.status_code}"
                logger.warning("[TELEGRAM] sendPhoto failed (%s), falling back to text", desc)
            except Exception as e:
                logger.warning("[TELEGRAM] sendPhoto failed (%s), falling back to text", type(e).__name__)
            break

    for _ in range(2):
        try:
            resp = requests.post(
                f"https://api.telegram.org/bot{token}/sendMessage",
                json={
                    "chat_id": cid,
                    "text": body,
                    "disable_notification": False,
                    "reply_markup": reply_markup,
                },
                timeout=6,
            )
            data = resp.json() if "json" in resp.headers.get("content-type", "") else {}
            if resp.ok and data.get("ok"):
                return True, "Sent"
            migrated = _tg_extract_migrated_id(data)
            if migrated and migrated != cid:
                logger.warning("[TELEGRAM] Group upgraded to supergroup; auto-switching chat_id to %s", migrated)
                _MIGRATED_TELEGRAM_CHAT_IDS[orig_cid] = migrated
                cid = migrated
                continue
            desc = data.get("description") or f"HTTP {resp.status_code}"
            logger.error("[TELEGRAM] Failed to dispatch alert: %s", desc)
            return False, f"Telegram API error: {desc}"
        except Exception as e:
            logger.error("[TELEGRAM] Failed to dispatch alert: %s", type(e).__name__)
            return False, f"Telegram request failed: {type(e).__name__}"

# --- VOICE ALERTS LOGIC ---
ALERTS_FILE = os.path.join(BASE_DIR, 'config/alert_settings.json')

def load_alert_settings():
    if os.path.exists(ALERTS_FILE):
        try:
            with open(ALERTS_FILE, 'r') as f:
                data = json.load(f)

                if "volume" not in data:
                    data["volume"] = 100
                if "tts_volume" not in data:
                    data["tts_volume"] = 100
                if "tts_voice" not in data:
                    data["tts_voice"] = tts_engine.DEFAULT_VOICE
                if "tts_rate" not in data:
                    data["tts_rate"] = tts_engine.DEFAULT_RATE
                if "isp_failover" not in data:
                    data["isp_failover"] = True
                if "mute_schedules" not in data:
                    data["mute_schedules"] = []
                return data
        except: pass
    return {"high_discharge": True, "low_soc": True, "full_charge": True, "isp_failover": True, "volume": 100, "tts_volume": 100, "tts_voice": tts_engine.DEFAULT_VOICE, "tts_rate": tts_engine.DEFAULT_RATE, "mute_schedules": []}

TTS_CACHE_DIR = os.path.join(BASE_DIR, "audio/tts_cache")
TTS_PHRASES_FILE = os.path.join(BASE_DIR, "config/tts_phrases.json")
TTS_PHRASES_AUDIO_DIR = os.path.join(BASE_DIR, "audio/tts_phrases")
alert_config = load_alert_settings()
tts_engine.prewarm_common_alerts(alert_config.get("tts_voice"), TTS_CACHE_DIR, rate=alert_config.get("tts_rate"))

@app.route('/api/alerts', methods=['GET', 'POST'])
def handle_alerts():
    global alert_config
    if request.method == 'POST':
        payload = request.get_json(silent=True) or {}
        prev_voice = alert_config.get("tts_voice")
        prev_rate = alert_config.get("tts_rate")
        merged = dict(load_alert_settings())
        merged.update(payload)
        merged["tts_voice"] = tts_engine.resolve_voice(merged.get("tts_voice"))
        merged["tts_rate"] = tts_engine.resolve_rate(merged.get("tts_rate"))
        alert_config = merged
        with open(ALERTS_FILE, 'w') as f:
            json.dump(alert_config, f)
        new_voice = alert_config.get("tts_voice")
        new_rate = alert_config.get("tts_rate")
        if (new_voice and new_voice != prev_voice) or (new_rate != prev_rate):
            tts_engine.prewarm_common_alerts(new_voice, TTS_CACHE_DIR, rate=new_rate)
            get_cctv_alarm_manager().prewarm_voice_cache()
            prewarm_cctv_tts_phrases([*FIRE_PHRASES, *solar_alarms.VOICE.values()])
        return jsonify({"status": "success", "tts_voice": new_voice, "tts_rate": new_rate})
    return jsonify(alert_config)

@app.route('/api/tts/cache', methods=['GET', 'POST'])
def tts_cache_endpoint():
    settings = load_alert_settings()
    if request.method == 'POST':
        payload = request.get_json(silent=True) or {}
        voice = tts_engine.resolve_voice(payload.get("voice") or settings.get("tts_voice"))
        rate = tts_engine.resolve_rate(payload.get("rate") if payload.get("rate") is not None else settings.get("tts_rate"))
        status = tts_engine.prewarm_sync(voice, TTS_CACHE_DIR, rate=rate)
        return jsonify({"status": "success", **status})
    voice = request.args.get("voice") or settings.get("tts_voice")
    rate = request.args.get("rate") if request.args.get("rate") is not None else settings.get("tts_rate")
    return jsonify({"status": "success", **tts_engine.cache_status(voice, TTS_CACHE_DIR, rate=rate)})

@app.route('/api/tts/phrases', methods=['GET', 'POST'])
def tts_phrases_endpoint():
    if request.method == 'POST':
        if session.get('user_role') != 'admin':
            return jsonify({"status": "error", "message": "Admin only"}), 403
        payload = request.get_json(silent=True) or {}
        settings = load_alert_settings()
        text = (payload.get("text") or "").strip()
        label = (payload.get("label") or "").strip()
        voice = payload.get("voice") or settings.get("tts_voice")
        rate = payload.get("rate") if payload.get("rate") is not None else settings.get("tts_rate")
        if not text:
            return jsonify({"status": "error", "message": "Phrase text is required"}), 400
        try:
            entry = tts_phrases.add_phrase(TTS_PHRASES_FILE, TTS_PHRASES_AUDIO_DIR, text, label=label, voice=voice, rate=rate)
            return jsonify({"status": "success", "phrase": entry}), 201
        except Exception as e:
            logger.error(f"Failed to save TTS phrase: {e}")
            return jsonify({"status": "error", "message": str(e)}), 500
    phrases = tts_phrases.list_phrases(TTS_PHRASES_FILE, TTS_PHRASES_AUDIO_DIR)
    return jsonify({"status": "success", "phrases": phrases})

@app.route('/api/tts/phrases/<phrase_id>/play', methods=['POST'])
def play_tts_phrase_endpoint(phrase_id):
    payload = request.get_json(silent=True) or {}
    target = payload.get("target", "pi")
    try:
        item, mp3_path = tts_phrases.ensure_phrase_audio(TTS_PHRASES_FILE, TTS_PHRASES_AUDIO_DIR, phrase_id)
        if not item:
            return jsonify({"status": "error", "message": "Phrase not found"}), 404
        if target == "pi":
            current_settings = load_alert_settings()
            vol = current_settings.get("tts_volume", 100)
            scale_factor = int(32768 * (vol / 100.0))
            silence_file = os.path.join(BASE_DIR, "audio/silence.mp3")
            play_args = ["mpg123", "-f", str(scale_factor)]
            if os.path.exists(silence_file):
                play_args.append(silence_file)
            play_args.append(mp3_path)
            subprocess.Popen(play_args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return jsonify({"status": "success", "message": f"Playing {item['label']}"}), 200
        from flask import send_file
        return send_file(mp3_path, mimetype='audio/mpeg', as_attachment=False, download_name=f"{phrase_id}.mp3")
    except Exception as e:
        logger.error(f"Failed to play TTS phrase {phrase_id}: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/tts/phrases/<phrase_id>', methods=['DELETE'])
def delete_tts_phrase_endpoint(phrase_id):
    if session.get('user_role') != 'admin':
        return jsonify({"status": "error", "message": "Admin only"}), 403
    deleted = tts_phrases.delete_phrase(TTS_PHRASES_FILE, TTS_PHRASES_AUDIO_DIR, phrase_id)
    if not deleted:
        return jsonify({"status": "error", "message": "Phrase not found"}), 404
    return jsonify({"status": "success"})

@app.route('/api/alerts/test', methods=['POST'])
def test_alert():
    vol = alert_config.get("volume", 100)
    say(f"This is a test of the solar alerts. Volume is at {vol} percent.")
    return jsonify({"status": "success"})

def say(text, use_tts_volume=False, voice=None, rate=None, effect=None):
    """Generates audio with cached edge-tts segments (pipelined playback) + gTTS fallback over hardware speaker"""
    try:
        def run_tts():
            current_settings = load_alert_settings()
            
            if use_tts_volume:
                vol = current_settings.get("tts_volume", 100)
            else:
                vol = current_settings.get("volume", 100)

            # --- CHRONO SCHEDULE VOLUME SCALER ---
            if not use_tts_volume:
                now_time = datetime.now().time()
                for window in current_settings.get("mute_schedules", []):
                    try:
                        start_t = datetime.strptime(window["start"], "%H:%M").time()
                        end_t = datetime.strptime(window["end"], "%H:%M").time()
                        
                        if start_t <= end_t:
                            is_active_window = (start_t <= now_time <= end_t)
                        else:
                            is_active_window = (now_time >= start_t or now_time <= end_t)
                            
                        if is_active_window:
                            vol = int(window.get("volume", 0)) 
                            print(f"[SCHEDULE ACTIVE] Volume scaled to {vol}% via profile: '{window.get('label')}'")
                            
                            if vol <= 0:
                                return
                            break
                    except Exception as parse_err:
                        print(f"Error parsing schedule volume block: {parse_err}")
                
            scale_factor = int(32768 * (vol / 100.0))
            selected_voice = tts_engine.resolve_voice(voice or current_settings.get("tts_voice"))
            selected_rate = tts_engine.resolve_rate(rate if rate is not None else current_settings.get("tts_rate"))
            segments = tts_engine.split_segments(text)
            if not segments:
                return

            from concurrent.futures import ThreadPoolExecutor
            silence_file = os.path.join(BASE_DIR, "audio/silence.mp3")
            temp_files = []

            def _prep(seg):
                path, is_temp = tts_engine.get_or_synthesize_file(seg, voice=selected_voice, rate=selected_rate, cache_dir=TTS_CACHE_DIR)
                if not effect:
                    return path, is_temp
                try:
                    return monster_voice.convert_file(path, effect), True
                finally:
                    if is_temp:
                        os.unlink(path)

            try:
                with ThreadPoolExecutor(max_workers=min(2, len(segments))) as pool:
                    futures = [pool.submit(_prep, seg) for seg in segments]
                    for idx, fut in enumerate(futures):
                        try:
                            audio_path, is_temp = fut.result()
                            if is_temp:
                                temp_files.append(audio_path)
                        except Exception as e:
                            print(f"[TTS] Segment synthesis error: {e}")
                            continue

                        play_args = ["mpg123", "-f", str(scale_factor)]
                        if idx == 0 and os.path.exists(silence_file):
                            play_args.append(silence_file)
                        play_args.append(audio_path)
                        res = subprocess.run(play_args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                        if res.returncode != 0:
                            break
            finally:
                for p in temp_files:
                    try:
                        os.unlink(p)
                    except OSError:
                        pass

        Thread(target=run_tts, daemon=True).start()
    except Exception as e:
        print(f"Failed to execute say(): {e}")
@app.route('/api/phone_speak', methods=['POST'])
def phone_speak():
    payload = request.get_json(silent=True) or {}
    text = (payload.get('text') or '').strip()
    if not text:
        return jsonify({"status": "error", "message": "No text provided"}), 400
        
    try:
        import io
        from flask import send_file

        settings = load_alert_settings()
        selected_voice = tts_engine.resolve_voice(payload.get('voice') or settings.get("tts_voice"))
        selected_rate = tts_engine.resolve_rate(payload.get('rate') if payload.get('rate') is not None else settings.get("tts_rate"))
        audio_bytes = tts_engine.synthesize_mp3_bytes(text, voice=selected_voice, rate=selected_rate, cache_dir=TTS_CACHE_DIR)
        effect = monster_voice.wanted(payload)
        if effect:
            audio_bytes = monster_voice.convert(audio_bytes, effect)
        audio_stream = io.BytesIO(audio_bytes)
        audio_stream.seek(0)
        
        return send_file(
            audio_stream,
            mimetype='audio/mpeg',
            as_attachment=False,
            download_name='speak.mp3'
        )
    except Exception as e:
        logger.error(f"Device streaming TTS engine error: {str(e)}")
        return jsonify({"status": "error", "message": str(e)}), 500
        
@app.route('/api/list_sfx', methods=['GET'])
def list_sfx():
    sound_dir = os.path.join(BASE_DIR, "audio/sounds")
    if not os.path.exists(sound_dir):
        try:
            os.makedirs(sound_dir)
        except Exception as e:
            return jsonify({"status": "error", "message": str(e)}), 500
            
    try:
        files = [f.replace('.mp3', '') for f in os.listdir(sound_dir) if f.endswith('.mp3')]
        files.sort()
        return jsonify({"status": "success", "sounds": files}), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500
        
@app.route('/api/play_sfx', methods=['POST'])
def play_sfx_endpoint():
    data = request.get_json(silent=True) or {}
    effect = data.get('effect', '').strip()
    target = data.get('target', 'pi')
    
    if not effect:
        return jsonify({"status": "error", "message": "No effect name provided"}), 400
        
    sound_dir = os.path.join(BASE_DIR, "audio/sounds")
    safe_name = os.path.basename(f"{effect}.mp3")
    file_path = os.path.join(sound_dir, safe_name)
    
    if not os.path.exists(file_path):
        return jsonify({"status": "error", "message": f"Sound file missing: {safe_name}"}), 404

    if target == 'pi':
        try:
            def run_sfx_player():
                current_settings = load_alert_settings()
                vol = current_settings.get("tts_volume", 100)
                scale_factor = int(32768 * (vol / 100.0))
                
                silence_path = os.path.join(BASE_DIR, "audio/silence.mp3")
                cmd = ["mpg123", "-f", str(scale_factor)]
                if os.path.exists(silence_path):
                    cmd.append(silence_path)
                cmd.append(file_path)
                
                subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

            threading.Thread(target=run_sfx_player, daemon=True).start()
            return jsonify({"status": "success", "message": f"Playing {safe_name} on Pi"}), 200
        except Exception as e:
            return jsonify({"status": "error", "message": str(e)}), 500
    else:
        try:
            from flask import send_file
            return send_file(file_path, mimetype='audio/mpeg', as_attachment=False)
        except Exception as e:
            return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/stop_audio', methods=['POST'])
def stop_audio_endpoint():
    try:
        subprocess.run(["killall", "-q", "mpg123"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return jsonify({"status": "success", "message": "Hardware playback stopped"}), 200
    except Exception as e:
        logger.error(f"Error terminating audio process: {str(e)}")
        return jsonify({"status": "error", "message": str(e)}), 500
        
# ==============================================================================
# EARTHQUAKE EMERGENCY ALARM INTERFACE & CONTROLS
# ==============================================================================

EQ_SETTINGS_FILE = os.path.join(BASE_DIR, 'config/earthquake_settings.json')
EARTHQUAKE_LOCK = threading.Lock()
IS_EARTHQUAKE_RUNNING = False
LAST_EQ_TRIGGER_TIME = 0
EMERGENCY_STOPPED_AT = 0  # last press of STOP ACTIVE ALARM

def load_eq_settings():
    if os.path.exists(EQ_SETTINGS_FILE):
        try:
            with open(EQ_SETTINGS_FILE, 'r') as f:
                return json.load(f)
        except:
            pass
    return {"duration": 30, "volume": 100, "sound": "earthquake_siren"}

def save_eq_settings(settings):
    with open(EQ_SETTINGS_FILE, 'w') as f:
        json.dump(settings, f, indent=4)

@app.route('/api/earthquake/settings', methods=['GET', 'POST'])
def handle_eq_settings():
    if request.method == 'POST':
        if session.get('user_role') != 'admin':
            return jsonify({'status': 'error', 'message': 'Unauthorized'}), 401
        settings = request.get_json(silent=True) or {}
        save_eq_settings(settings)
        return jsonify({'status': 'success', 'message': 'Settings saved'})
    return jsonify(load_eq_settings())

@app.route('/api/stop_earthquake', methods=['POST'])
def stop_earthquake_alert():
    global IS_EARTHQUAKE_RUNNING, LAST_EQ_TRIGGER_TIME, EMERGENCY_STOPPED_AT
    with EARTHQUAKE_LOCK:
        IS_EARTHQUAKE_RUNNING = False
        
    LAST_EQ_TRIGGER_TIME = 0 
    EMERGENCY_STOPPED_AT = time.time()  # also ends the repeating phone alerts
    
    subprocess.run(["killall", "-q", "mpg123"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return jsonify({"status": "success", "message": "Emergency alarm halted and cooldown reset."}), 200

@app.route('/api/webhook/earthquake', methods=['POST'])
def earthquake_emergency_fixed_time():
    global IS_EARTHQUAKE_RUNNING, LAST_EQ_TRIGGER_TIME
    
    now = time.time()
    if now - LAST_EQ_TRIGGER_TIME < 120:
        return jsonify({"status": "ignored", "message": "Debounced duplicate trigger."}), 200

    if IS_EARTHQUAKE_RUNNING:
        return jsonify({"status": "ignored", "message": "Alarm already running."}), 200

    with EARTHQUAKE_LOCK:
        if IS_EARTHQUAKE_RUNNING:
            return jsonify({"status": "ignored", "message": "Alarm already running."}), 200
        IS_EARTHQUAKE_RUNNING = True
        LAST_EQ_TRIGGER_TIME = now

    logger.warning("[EMERGENCY] Earthquake alert triggered.")
    CCTV_EMERGENCY.trigger("earthquake")  # never blocks

    def run_siren_sequence():
        global IS_EARTHQUAKE_RUNNING
        cfg = load_eq_settings()
        duration = int(cfg.get("duration", 30))
        vol = int(cfg.get("volume", 100))
        sound_name = cfg.get("sound", "earthquake_siren")
        scale_factor = int(32768 * (vol / 100.0))
        siren_path = os.path.join(BASE_DIR, f"audio/sounds/{sound_name}.mp3")

        end_time = time.time() + duration
        try:
            while time.time() < end_time and IS_EARTHQUAKE_RUNNING:
                if os.path.exists(siren_path):
                    subprocess.run(
                        ["mpg123", "-f", str(scale_factor), os.path.join(BASE_DIR, "audio/silence.mp3"), siren_path],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL
                    )
                else:
                    say("Earthquake detected. Take cover immediately.")
                    time.sleep(4)
        except Exception as e:
            logger.error(f"[EMERGENCY] Siren playback error: {e}")
        finally:
            with EARTHQUAKE_LOCK:
                IS_EARTHQUAKE_RUNNING = False
            logger.info("[EMERGENCY] Alarm completed.")

    threading.Thread(target=run_siren_sequence, daemon=True).start()
    # Phones only: the siren above always sounds. Channels are chosen on the Alerts tab.
    route.send("earthquake", "EARTHQUAKE at home", "Drop, cover and hold on. Go outside when the shaking stops.",
               repeat_until=lambda: EMERGENCY_STOPPED_AT > now, priority=5, sound="siren", tags="rotating_light")
    return jsonify({"status": "success", "message": "Earthquake alarm initiated."}), 200

# ==============================================================================
# 10.5 TUYA SMOKE ALARM LOCAL DAEMON (DUAL MULTI-ROOM)
# ==============================================================================

SMOKE_ALARMS = [
    {
        "name": "Kitchen",
        "id": os.environ.get("SMOKE_KITCHEN_ID", ""),
        "ip": os.environ.get("SMOKE_KITCHEN_IP", ""),
        "key": os.environ.get("SMOKE_KITCHEN_KEY", "")
    },
    {
        "name": "Sala",
        "id": os.environ.get("SMOKE_SALA_ID", ""),
        "ip": os.environ.get("SMOKE_SALA_IP", ""),
        "key": os.environ.get("SMOKE_SALA_KEY", "")
    }
]

def _fire_text(room_name, test=False):
    return ("This is a test of the fire alarm. There is no emergency." if test else
            f"Emergency. Smoke detected in the {room_name}. Please evacuate immediately.")


# Made at startup and kept on disk, so they play even when the internet is down.
FIRE_PHRASES = [_fire_text(alarm["name"]) for alarm in SMOKE_ALARMS] + [_fire_text("", test=True)]
FIRE_VOICE_WAIT = 4  # seconds the siren may wait for a voice that is not saved yet


def run_fire_sequence(room_name, test=False):
    """Executes the perfectly timed Sandwiched Fire Alarm Sequence"""
    global IS_EARTHQUAKE_RUNNING, EARTHQUAKE_LOCK
    
    with EARTHQUAKE_LOCK:
        if IS_EARTHQUAKE_RUNNING:
            return
        IS_EARTHQUAKE_RUNNING = True
        
    logger.warning(f"[EMERGENCY] Fire sequence started for {room_name}")
    CCTV_EMERGENCY.trigger("firetest" if test else "fire")  # never blocks
    
    cfg = load_eq_settings()
    vol = int(cfg.get("volume", 100))
    scale_factor = int(32768 * (vol / 100.0))
    
    fire_siren = os.path.join(BASE_DIR, "audio/sounds/fire_alarm.mp3")
    silence = os.path.join(BASE_DIR, "audio/silence.mp3")
    
    try:
        # The voice is prepared while the first burst plays. It must never hold up the siren.
        voice_ready = None
        try:
            alerts = load_alert_settings()
            voice_ready = tts_engine.start_file(_fire_text(room_name, test), voice=alerts.get("tts_voice"),
                                                rate=alerts.get("tts_rate"), cache_dir=TTS_CACHE_DIR)
        except Exception as e:
            logger.error(f"Fire TTS error: {e}")

        # STEP 1: The Initial 2-Second Alarm burst
        if os.path.exists(fire_siren):
            subprocess.run(["mpg123", "-f", str(scale_factor), silence, fire_siren], 
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            
        # STEP 2: The Sandwiched Voice Warning
        if IS_EARTHQUAKE_RUNNING:
            voice = voice_ready(FIRE_VOICE_WAIT) if voice_ready else None
            if voice:
                subprocess.run(["mpg123", "-f", str(scale_factor), silence, voice[0]],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                if voice[1]:
                    try:
                        os.remove(voice[0])
                    except OSError:
                        pass
            else:
                logger.error("[EMERGENCY] No voice warning in time, siren only")
                
        # STEP 3: The 60-Second Looping Alarm
        end_time = time.time() + 60
        while time.time() < end_time and IS_EARTHQUAKE_RUNNING:
            if os.path.exists(fire_siren):
                subprocess.run(["mpg123", "-f", str(scale_factor), silence, fire_siren], 
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            else:
                time.sleep(2)
                
    except Exception as e:
        logger.error(f"[EMERGENCY] Fire sequence error: {e}")
    finally:
        with EARTHQUAKE_LOCK:
            IS_EARTHQUAKE_RUNNING = False
        logger.info("[EMERGENCY] Fire sequence completed or halted.")

def smoke_alarm_local_thread():
    """Continuously polls the local IPs for multiple smoke alarms."""
    devices = []
    
    for alarm in SMOKE_ALARMS:
        dev = tinytuya.OutletDevice(alarm["id"], alarm["ip"], alarm["key"])
        dev.set_version(3.3) 
        dev.set_socketTimeout(1) 
        devices.append({"name": alarm["name"], "dev": dev, "last_trigger": 0})
    
    while True:
        for item in devices:
            try:
                payload = item["dev"].status()
                
                if payload and 'dps' in payload:
                    is_alarming = payload['dps'].get('1') == 'alarm'
                    
                    if is_alarming:
                        now = time.time()
                        if now - item["last_trigger"] > 75:
                            item["last_trigger"] = now
                            threading.Thread(target=run_fire_sequence, args=(item['name'],), daemon=True).start()
            except Exception:
                pass 
            
        time.sleep(1) 

def smoke_alert_is_real(dev_id, ip, room):
    """True if the detector reports smoke. Detectors also wake up for routine battery checks."""
    # --- ATTEMPT 1: INSTANT CLOUD VERIFICATION ---
    try:
        cloud = tinytuya.Cloud(
            apiRegion="us",
            apiKey=os.environ.get("TUYA_API_KEY"),
            apiSecret=os.environ.get("TUYA_API_SECRET")
        )
        status = cloud.getstatus(dev_id)
        # tinytuya returns errors (expired plan, quota, no token) as a normal reply without readings.
        readings = [i["value"] for i in status["result"] if str(i["code"]) in ('1', 'smoke_sensor_status')]
        if not readings:
            raise ValueError("no smoke reading in the reply")
        if "alarm" in readings:
            logger.warning(f"[EMERGENCY] Instant Cloud: Smoke verified in {room}!")
            return True
        logger.info(f"[ROUTINE] Instant Cloud: {room} battery check ignored.")
        return False
    except Exception as e:
        logger.error(f"[NETWORK ERROR] No usable Tuya answer for {room}: {e!r}. Falling back to 14s offline test.")

    # --- ATTEMPT 2: OFFLINE FAIL-SAFE (a routine check drops off Wi-Fi, a real alarm stays on) ---
    time.sleep(14)
    if os.system(f"ping -c 1 -W 1 {ip} > /dev/null 2>&1") == 0:
        logger.warning(f"[EMERGENCY] Offline Fallback: {room} STILL online after 14s. Triggering sirens!")
        return True
    logger.info(f"[ROUTINE] Offline Fallback: {room} dropped off. Battery check ignored.")
    return False

@app.route('/api/webhook/smoke_alarm', methods=['POST'])
def smoke_alarm_webhook():
    """Hybrid Trigger: Instant Cloud check, with a 14s Offline fallback."""
    data = request.get_json(silent=True) or {}
    room = data.get("room", "Unknown")

    # "Test Fire" button on the Alerts tab: plays the real siren, signed-in admins only.
    if room == "Console UI" and session.get('user_role') == 'admin':
        threading.Thread(target=lambda: run_fire_sequence(room, test=True), daemon=True).start()
        return jsonify({"status": "processing", "message": "Fire siren test started"}), 200

    device_map = {
        "Sala": {"id": os.environ.get("SMOKE_SALA_ID", ""), "ip": os.environ.get("SMOKE_SALA_IP", "")},
        "Kitchen": {"id": os.environ.get("SMOKE_KITCHEN_ID", ""), "ip": os.environ.get("SMOKE_KITCHEN_IP", "")}
    }

    if room not in device_map:
        return jsonify({"status": "ignored", "message": "Unknown room"}), 200

    dev_id = device_map[room]["id"]
    ip = device_map[room]["ip"]

    def hybrid_verify_and_trigger():
        if smoke_alert_is_real(dev_id, ip, room):
            # Background send: the siren below starts at once, whatever ntfy does.
            started = time.time()
            route.send("fire", f"FIRE: {room}", f"Smoke detected in the {room}. Evacuate now.",
                       repeat_until=lambda: EMERGENCY_STOPPED_AT > started, priority=5, sound="siren",
                       tags="rotating_light")
            run_fire_sequence(room)

    threading.Thread(target=hybrid_verify_and_trigger, daemon=True).start()
    return jsonify({"status": "processing", "message": f"Hybrid verification started for {room}"}), 200

@app.route('/api/emergency_status', methods=['GET'])
def get_emergency_status():
    global IS_EARTHQUAKE_RUNNING
    return jsonify({"running": IS_EARTHQUAKE_RUNNING}), 200

# ==============================================================================
# 12. MIKROTIK HOTSPOT SYNC DATA EXPORT ENDPOINT
# ==============================================================================
@app.route('/api/sync/local_users', methods=['GET'])
def get_sync_local_users():
    local_file = os.path.join(BASE_DIR, "mikrotik/mikrotik_data/local/local_users.json")
    if os.path.exists(local_file):
        try:
            with open(local_file, 'r') as f:
                return jsonify(json.load(f))
        except Exception as e:
            return jsonify({"status": "error", "message": str(e)}), 500
    return jsonify([])

# ==============================================================================
# 12.5 DAILY WI-FI CODE DELIVERY & DASHBOARD ROUTES
# ==============================================================================
DAILY_CODES_FILE = os.path.join(BASE_DIR, "mikrotik/daily_wifi_codes.json")

@app.route('/api/get_daily_wifi_codes', methods=['GET'])
def get_daily_wifi_codes():
    """Serves the generated codes directly to the Web UI dashboard."""
    if os.path.exists(DAILY_CODES_FILE):
        try:
            with open(DAILY_CODES_FILE, 'r') as f:
                return jsonify({"status": "success", "data": json.load(f), "login_url": f"http://{MT_HOST}/login"})
        except Exception as e:
            return jsonify({"status": "error", "message": str(e)}), 500
    return jsonify({"status": "success", "data": {"guest": "No Code", "helper": "No Code", "updated": "N/A"}})

# ==============================================================================
# 12.6 REDTOP BOARDER VOUCHER GENERATOR & CONSUMER API
# ==============================================================================
VOUCHERS_JSON_FILE = os.path.join(BASE_DIR, "mikrotik/Vouchers.json")

boarder_vouchers = voucher_store.VoucherStore(VOUCHERS_JSON_FILE)

@app.route('/api/vouchers/generate', methods=['POST'])
def api_generate_vouchers():
    data = request.get_json(silent=True) or {}
    users = data.get("users", [])
    target_router = MT_ROUTERS.get("redtop", "10.0.0.1")

    if not users:
        return jsonify({"status": "error", "message": "No users provided"}), 400
    try:  # check everything before saving or sending anything: these go inside router commands
        price = safe_fields.voucher_text(data.get("price", "5"), 16)
        users = [{"username": safe_fields.voucher_text(u)} if not isinstance(u, dict) else
                 {k: safe_fields.voucher_text(v, 200 if k == "comment" else 64) for k, v in u.items()} for u in users]
    except (ValueError, TypeError) as bad:
        return jsonify({"status": "error", "message": str(bad)}), 400

    ssh_commands = []
    for u in users:
        uname = u.get("username", "")
        pwd = u.get("password", "")
        profile = u.get("profile", "default")
        server = u.get("server", "all")
        comment = u.get("comment", "")
        uptime = u.get("limit_uptime", "")
        bytes_tot = u.get("limit_bytes_total", "")

        pwd_arg = f' password="{pwd}"' if pwd else ''
        uptime_arg = f' limit-uptime="{uptime}"' if uptime else ''
        bytes_arg = f' limit-bytes-total="{bytes_tot}"' if bytes_tot and bytes_tot != "0" else ''

        ssh_commands.append(f'/ip hotspot user add name="{uname}"{pwd_arg} server="{server}" profile="{profile}" comment="{comment}"{uptime_arg}{bytes_arg}')

    # 1. Update Vouchers.json. If that fails, nothing goes to the router either.
    try:
        boarder_vouchers.add(price, [u.get("username", "") for u in users])
    except (voucher_store.VouchersUnreadable, OSError) as e:
        logger.error(f"[VOUCHER] Vouchers.json not changed: {e}")
        return jsonify({"status": "error", "message": "The voucher list could not be read or saved. Nothing was changed or sent to the router."}), 500

    # 2. Push batch directly to Redtop MikroTik (10.0.0.1) over Tailscale via SSH
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        client.connect(target_router, username=MT_USER, password=MT_PASS, timeout=12, key_filename=(MT_SSH_KEY if os.path.exists(MT_SSH_KEY) else None))
        batch_script = "\n".join(ssh_commands)
        _, stdout, stderr = client.exec_command(batch_script)
        err = stderr.read().decode().strip()
        client.close()

        if err:
            logger.warning(f"[VOUCHER] Redtop MikroTik warning: {err}")
            return jsonify({"status": "warning", "message": f"Saved to JSON with router notice: {err}"})

        logger.info(f"[VOUCHER] Successfully provisioned {len(users)} vouchers to Redtop router.")
        return jsonify({"status": "success", "message": f"{len(users)} vouchers sent to Redtop router and saved to tier {price}."})

    except Exception as ssh_err:
        logger.error(f"[VOUCHER] SSH provisioning failed to Redtop: {ssh_err}")
        return jsonify({"status": "error", "message": f"Saved to JSON but Redtop SSH failed: {str(ssh_err)}"}), 500

@app.route('/api/vouchers/consume', methods=['GET', 'POST'])
def api_consume_voucher():
    # MikroTik /tool fetch passes the authenticated voucher as ?code=XXXX
    code = (
        request.args.get("code")
        or request.form.get("code")
        or (request.get_json(silent=True) or {}).get("code")
    )

    if not code:
        return jsonify({"status": "error", "message": "Missing code"}), 400

    code = code.strip()
    try:
        matched_tier = boarder_vouchers.take(code)
    except (voucher_store.VouchersUnreadable, OSError) as e:
        # Still 200: the router's login script calls this, and an error could stop the rest of that script
        logger.error(f"[VOUCHER] Used code {code} not removed, Vouchers.json: {e}")
        return jsonify({"status": "error", "message": "The voucher list could not be read or saved."}), 200

    if matched_tier is not None:
        logger.info(f"[VOUCHER] Consumed code {code} from tier {matched_tier}.")
        return jsonify({"status": "success", "message": f"Code {code} removed from tier {matched_tier}."}), 200

    return jsonify({"status": "ignored", "message": f"Code {code} not in active tracking list."}), 200

@app.route('/api/guestvoucher', methods=['GET'])
def get_guest_voucher():
    filepath = '/home/orangepi/flask/mikrotik/daily_wifi_codes.json'
    if os.path.exists(filepath):
        with open(filepath, 'r') as f:
            return jsonify(json.load(f))
    return jsonify({"error": "File not found"}), 404
    
    
# ==============================================================================
# REDTOP MIKROTIK AUDIT RECONCILER (via Paramiko SSH)
# ==============================================================================
@app.route('/api/mikrotik/redtop_active_codes', methods=['GET'])
def get_redtop_mikrotik_active_codes():
    target_router = MT_ROUTERS.get("redtop", "10.0.0.1")
    
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        client.connect(target_router, username=MT_USER, password=MT_PASS, timeout=10, key_filename=(MT_SSH_KEY if os.path.exists(MT_SSH_KEY) else None))
        # Pull only name attributes terse and without-paging to prevent truncation
        stdin, stdout, stderr = client.exec_command('/ip hotspot user print terse without-paging')
        output = stdout.read().decode('utf-8', errors='ignore')
        err = stderr.read().decode('utf-8', errors='ignore')
        client.close()

        if err and "syntax error" in err.lower():
            return jsonify({"success": False, "router_target": "redtop_10.0.0.1", "error": err}), 500

        # Regex match all name="XXXX" or name=XXXX tokens from terse output
        found_codes = re.findall(r'name="?([^"\s]+)"?', output)

        # Safety safeguard: Ensure router actually returned a non-trivial list
        if len(found_codes) < 3:
            return jsonify({
                "success": False,
                "router_target": "redtop_10.0.0.1",
                "error": f"Safety abort: Router returned only {len(found_codes)} codes. Check 10.0.0.1 connection."
            }), 400

        return jsonify({
            "success": True,
            "router_target": "redtop_10.0.0.1",
            "total": len(found_codes),
            "codes": found_codes
        })

    except Exception as e:
        logger.error(f"[AUDIT] SSH error connecting to Redtop (10.0.0.1): {e}")
        return jsonify({
            "success": False,
            "router_target": "redtop_10.0.0.1",
            "error": f"Failed to connect to Redtop MikroTik: {str(e)}"
        }), 500

# ==============================================================================
# 14. JELLYFIN/immich login
# ==============================================================================


# Jellyfin local address & mapped user tokens or credentials
JELLYFIN_BASE_URL = "http://10.0.100.6:8096"


# Mapped credentials from your config
# JELLYFIN_USER_MAP="you@example.com:jellyfin_user:admin,family@example.com:shared_user:shared"
JELLYFIN_USER_MAP = {
    f[0]: {"user": f[1], "pass": os.environ.get("JELLYFIN_ADMIN_PASS" if (len(f) > 2 and f[2] == "admin") else "JELLYFIN_SHARED_PASS")}
    for f in _parse_pairs(os.environ.get("JELLYFIN_USER_MAP", "")) if len(f) >= 2
}

@app.route('/api/jellyfin/quick_connect', methods=['POST'])
def jellyfin_quick_connect():
    data = request.get_json(silent=True) or {}
    code = data.get('code', '').strip().upper()
    email = (session.get('user_email') or '').strip().lower()  # never the address the browser sends

    if not code or not email:
        return jsonify({'status': 'error', 'message': 'Missing code or email.'})

    if not code.isalnum():
        return jsonify({'status': 'error', 'message': 'Invalid code.'})

    JELLYFIN_URL = "http://10.0.100.6:8096"
    # PASTE YOUR FRESH API KEY HERE:
    JELLYFIN_API_KEY = os.environ.get("JELLYFIN_API_KEY")

    # Jellyfin's standard authorization header format
    auth_header = (
        f'MediaBrowser Client="RM-OPi-Dashboard", '
        f'Device="OrangePi", '
        f'DeviceId="RM-OPi-QuickConnect-Bridge", '
        f'Version="1.0.0", '
        f'Token="{JELLYFIN_API_KEY}"'
    )

    headers = {
        "Authorization": auth_header,
        "X-Emby-Token": JELLYFIN_API_KEY,
        "Content-Type": "application/json"
    }

    try:
        # 1. Fetch users from Jellyfin
        users_resp = requests.get(f"{JELLYFIN_URL}/Users", headers=headers, timeout=5)
        if users_resp.status_code != 200:
            logger.error(f"[JELLYFIN QC] Users lookup failed: {users_resp.status_code} - {users_resp.text}")
            return jsonify({'status': 'error', 'message': f'Jellyfin auth failed (HTTP {users_resp.status_code}). Check API Key.'})

        users = users_resp.json()
        target_user = None

        # Direct match by email/username
        for u in users:
            u_name = u.get('Name', '').lower()
            if u_name == email:
                target_user = u
                break

        # Fallback for admin email
        if not target_user and email in ADMIN_EMAILS:
            for u in users:
                u_name = u.get('Name', '').lower()
                if "rmdonesa" in u_name or u.get('Policy', {}).get('IsAdministrator'):
                    target_user = u
                    break

        if not target_user:
            return jsonify({'status': 'error', 'message': f'No Jellyfin user found for {email}.'})

        user_id = target_user['Id']

        # 2. Authorize Quick Connect code
        auth_url = f"{JELLYFIN_URL}/QuickConnect/Authorize?code={code}&userId={user_id}"
        auth_resp = requests.post(auth_url, headers=headers, timeout=5)

        if auth_resp.status_code in [200, 204]:
            return jsonify({'status': 'success', 'message': f'Device paired as {target_user["Name"]}!'})
        else:
            logger.error(f"[JELLYFIN QC] Authorize failed: {auth_resp.status_code} - {auth_resp.text}")
            return jsonify({'status': 'error', 'message': 'Invalid or expired Quick Connect code.'})

    except Exception as e:
        logger.error(f"[JELLYFIN QC] Exception: {e}")
        return jsonify({'status': 'error', 'message': f'Server error: {str(e)}'})

@app.route('/launch/immich')
def launch_immich_seamless():
    return redirect("https://photos.rmdonesa.com/auth/login?autoLaunch=1")

@app.route('/launch/jellyfin')
def launch_jellyfin_seamless():
    return redirect("https://media.rmdonesa.com/sso/OID/start/google")

# ==============================================================================
# 13.5 TAPO C100 3D PRINTER CAMERA & TIMELAPSE ENGINE
# ==============================================================================

TAPO_USER = os.environ.get("TAPO_USER")
TAPO_PASS = os.environ.get("TAPO_PASS")
TAPO_IP = "10.0.100.91"

TAPO_RTSP_SUB = f"rtsp://{TAPO_USER}:{TAPO_PASS}@{TAPO_IP}:554/stream2"
TAPO_RTSP_MAIN = f"rtsp://{TAPO_USER}:{TAPO_PASS}@{TAPO_IP}:554/stream1"

RECORD_DIR = os.path.join(BASE_DIR, 'timelapse')  # on the Pi, so videos survive a rebuild
os.makedirs(RECORD_DIR, exist_ok=True)
CAM3D_TIMELAPSE = printer_timelapse.Timelapse(
    RECORD_DIR, ("-rtsp_transport", "tcp", "-timeout", "10000000", "-i", TAPO_RTSP_MAIN))

def _tapo_not_here():
    """An error answer while the Tapo is a CCTV camera (Settings → CCTV), else None."""
    if cctv_cameras.tapo_use() == "printer":
        return None
    return jsonify({"status": "error", "message": "The Tapo is used as CCTV. Switch it in Settings → CCTV."}), 409

def gen_tapo_stream():
    os.environ["OPENCV_FFMPEG_CAPTURE_OPTIONS"] = "rtsp_transport;tcp"
    cap = cv2.VideoCapture(TAPO_RTSP_SUB, cv2.CAP_FFMPEG)
    while cap.isOpened() and cctv_cameras.tapo_use() == "printer":  # a page left open must not keep it going
        success, frame = cap.read()
        if not success:
            break
        _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 60])
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')
    cap.release()

@app.route('/api/camera/stream')
def camera_stream():
    if away := _tapo_not_here():
        return away
    return Response(gen_tapo_stream(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/api/camera/snapshot')
def camera_snapshot():
    if away := _tapo_not_here():
        return away
    os.environ["OPENCV_FFMPEG_CAPTURE_OPTIONS"] = "rtsp_transport;tcp"
    cap = cv2.VideoCapture(TAPO_RTSP_SUB, cv2.CAP_FFMPEG)
    success, frame = cap.read()
    cap.release()
    if not success:
        return "Camera unreachable", 503
    _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 75])
    return Response(buffer.tobytes(), mimetype='image/jpeg')



@app.route('/api/camera/timelapse', methods=['POST'])
def manage_timelapse():
    """Start or stop a timelapse of the printer camera. See printer_timelapse.py."""
    if session.get('user_role') not in ['admin', 'member']:
        return jsonify({'status': 'error', 'message': 'Unauthorized'}), 401
    data = request.get_json(silent=True)
    data = data if isinstance(data, dict) else {}
    if data.get('action') == 'start':
        if away := _tapo_not_here():
            return away
        try:
            seconds = int(data.get('duration') or 0)
        except (TypeError, ValueError):
            return jsonify({"status": "error", "message": "Invalid duration"}), 400
        message, ok = CAM3D_TIMELAPSE.start(seconds)
    elif data.get('action') == 'stop':
        message, ok = CAM3D_TIMELAPSE.stop()
    else:
        return jsonify({"status": "error", "message": "Invalid action"}), 400
    return jsonify({"status": "success" if ok else "error", "message": message}), 200 if ok else 409

@app.route('/api/camera/timelapse_status', methods=['GET'])
def timelapse_status():
    return jsonify({**CAM3D_TIMELAPSE.status(), "tapo_use": cctv_cameras.tapo_use()})

@app.route('/api/camera/download/<path:filename>')
def download_3drecord(filename):
    if session.get('user_role') not in ['admin', 'member']:
        return "Unauthorized", 401
    return send_from_directory(RECORD_DIR, filename, as_attachment=True)

@app.route('/api/camera/delete', methods=['POST'])
def delete_3drecords():
    if session.get('user_role') != 'admin':
        return jsonify({'status': 'error', 'message': 'Admin only'}), 403
    files = (request.get_json(silent=True) or {}).get('files', [])
    for f in files:
        safe_path = os.path.join(RECORD_DIR, os.path.basename(f))
        if os.path.exists(safe_path) and safe_path.endswith('.mp4'):
            try:
                os.remove(safe_path)
            except Exception:
                pass
    return jsonify({"status": "success", "message": "Selected files deleted."})


# ==============================================================================
# 14. APPLICATION ENTRYPOINT (Thread Initialization Sync)
# ==============================================================================


import urllib.request
import urllib.parse

_venv_sp = "/home/orangepi/octoeverywhere-env/lib/python3.10/site-packages"
if _venv_sp not in sys.path:
    sys.path.append(_venv_sp)
try:
    import paho.mqtt.client as paho_mqtt
except Exception:
    paho_mqtt = None

PRINTER_SETTINGS_FILE = os.path.join(BASE_DIR, "tuya/printer_settings.json")

printer_monitor_state = {
    "monitoring_enabled": True,
    "printers": {
        "elegoo_cc2": {
            "name": "Elegoo CC2", "ip": "10.0.100.82", "online": False, "state": "offline",
            "extruder_temp": 0.0, "extruder_target": 0.0, "bed_temp": 0.0, "bed_target": 0.0,
            "progress": 0, "print_time": "--", "time_left": "--", "est_finish": "--", "last_seen": 0
        },
        "snapmaker_u1": {
            "name": "Snapmaker U1", "ip": "10.0.100.85", "port": 7125, "online": False, "state": "offline",
            "extruder_temp": 0.0, "extruder_target": 0.0, "bed_temp": 0.0, "bed_target": 0.0,
            "toolheads": {}, "progress": 0, "print_time": "--", "time_left": "--", "est_finish": "--", "last_seen": 0
        }
    },
    "shutdown_rules": {
        "elegoo_cc2": {"enabled": False, "tuya_device_id": "", "temp_threshold": 50.0, "offset_minutes": 5, "shutdown_scheduled_at": None, "saw_active_print": False},
        "snapmaker_u1": {"enabled": False, "tuya_device_id": "", "temp_threshold": 50.0, "offset_minutes": 5, "shutdown_scheduled_at": None, "saw_active_print": False}
    }
}

if os.path.exists(PRINTER_SETTINGS_FILE):
    try:
        with open(PRINTER_SETTINGS_FILE, "r") as _pf:
            _saved = json.load(_pf)
            if "monitoring_enabled" in _saved:
                printer_monitor_state["monitoring_enabled"] = bool(_saved["monitoring_enabled"])
            for _pk, _rv in _saved.get("shutdown_rules", {}).items():
                if _pk in printer_monitor_state["shutdown_rules"] and isinstance(_rv, dict):
                    printer_monitor_state["shutdown_rules"][_pk].update(_rv)
    except Exception:
        pass

def save_printer_settings():
    try:
        os.makedirs(os.path.dirname(PRINTER_SETTINGS_FILE), exist_ok=True)
        with open(PRINTER_SETTINGS_FILE, "w") as _pf:
            json.dump({
                "monitoring_enabled": printer_monitor_state["monitoring_enabled"],
                "shutdown_rules": printer_monitor_state["shutdown_rules"]
            }, _pf, indent=4)
    except Exception as _e:
        logger.error(f"[PrinterMonitor] Failed saving settings: {_e}")

def _fmt_duration_hms(sec):
    try:
        s = max(0, int(float(sec)))
        h, rem = divmod(s, 3600)
        m, s = divmod(rem, 60)
        return f"{h:02d}:{m:02d}:{s:02d}" if h > 0 else f"{m:02d}:{s:02d}"
    except Exception:
        return "--"

def _fmt_est_finish(rem_sec):
    try:
        r = float(rem_sec)
        if r <= 0:
            return "--"
        return (datetime.now() + timedelta(seconds=r)).strftime("%I:%M %p")
    except Exception:
        return "--"

def _trigger_tuya_poweroff(device_id, state=False):
    if not device_id:
        return False
    raw_id = str(device_id).strip()
    dp = 1
    if "_" in raw_id:
        parts = raw_id.rsplit("_", 1)
        if parts[1].isdigit():
            raw_id = parts[0]
            dp = int(parts[1])
    logger.info(f"[PrinterMonitor] Sending Tuya state={state} to device={raw_id} dp={dp}")
    return trigger_inv_tuya_device(raw_id, dp, state)

def _elegoo_mqtt_worker():
    if paho_mqtt is None:
        logger.error("[ElegooMQTT] paho_mqtt import failed!")
        return
    # The printer pushes only changed values (method 6000 on api_status), so a full status
    # request (1002) every POLL_EVERY seconds is enough to fill gaps and prove we're registered.
    sn = os.environ.get("ELEGOO_SN") or "F010N6JTFZS1VD3"
    access_code = os.environ.get("ELEGOO_ACCESS_CODE") or "123456"  # factory default LAN code
    client_id = "1_PC_1619"
    reg_topic = f"elegoo/{sn}/api_register"
    req_topic = f"elegoo/{sn}/{client_id}/api_request"
    POLL_EVERY, REREGISTER_AFTER, STALE_AFTER = 10, 25, 30

    def do_register(client):
        try:
            reg_payload = json.dumps({"client_id": client_id, "request_id": f"{client_id}_req"})
            client.publish(reg_topic, reg_payload, qos=0)
        except Exception:
            pass

    def request_sync(client):
        try:
            client.publish(req_topic, json.dumps({"type": "PING"}), qos=0)
            req_payload = json.dumps({"id": int(time.time()), "method": 1002, "params": {}})
            client.publish(req_topic, req_payload, qos=0)
        except Exception:
            pass

    def on_connect(*args, **kwargs):
        client = args[0]
        rc = args[3] if len(args) > 3 else kwargs.get("rc", 0)
        if str(rc) in ["0", "Success", "ReasonCode.SUCCESS"]:
            # Only status pushes and replies meant for us, not other apps' traffic.
            client.subscribe(f"elegoo/{sn}/api_status")
            client.subscribe(f"elegoo/{sn}/{client_id}/api_response")
            client.subscribe(f"elegoo/{sn}/{client_id}_req/register_response")
            do_register(client)  # the register reply triggers request_sync

    def on_message(client, userdata, msg):
        try:
            raw = msg.payload.decode("utf-8", errors="ignore")
            payload = json.loads(raw)

            if "register_response" in msg.topic:
                request_sync(client)
                return
            if msg.topic.endswith(f"/{client_id}/api_response"):
                mqtt_state["last_reply"] = time.time()

            res = payload.get("result", {})
            if not isinstance(res, dict):
                return

            p_data = printer_monitor_state["printers"]["elegoo_cc2"]
            p_data["last_seen"] = time.time()
            p_data["online"] = True
            if p_data.get("state") == "offline":
                p_data["state"] = "standby"

            # Extruder temperatures
            if "extruder" in res and isinstance(res["extruder"], dict):
                ext = res["extruder"]
                if "temperature" in ext and ext["temperature"] is not None:
                    p_data["extruder_temp"] = float(ext["temperature"])
                if "target" in ext and ext["target"] is not None:
                    p_data["extruder_target"] = float(ext["target"])

            # Bed temperatures
            if "heater_bed" in res and isinstance(res["heater_bed"], dict):
                bed = res["heater_bed"]
                if "temperature" in bed and bed["temperature"] is not None:
                    p_data["bed_temp"] = float(bed["temperature"])
                if "target" in bed and bed["target"] is not None:
                    p_data["bed_target"] = float(bed["target"])

            # State & progress mapping (Elegoo CC2 puts state in print_status & progress in machine_status)
            found_state = None
            for pkey in ["print_status", "machine_status", "print", "print_stats", "status", "job"]:
                if pkey in res and isinstance(res[pkey], dict):
                    obj = res[pkey]
                    st_val = obj.get("state") or obj.get("print_status")
                    if isinstance(st_val, str) and st_val.strip():
                        found_state = st_val.strip().lower()
                    elif pkey == "machine_status" and "status" in obj and found_state is None:
                        m_code = obj.get("status")
                        if m_code == 2:
                            found_state = "printing"
                        elif m_code in (3, 4):
                            found_state = "paused"
                        elif m_code in (0, 1, 5):
                            found_state = "complete"
                    if "progress" in obj and obj["progress"] is not None:
                        val = float(obj["progress"])
                        p_data["progress"] = int(val * 100) if (0 < val <= 1.0) else int(val)
                    cur_t = obj.get("CurrentTicks") if obj.get("CurrentTicks") is not None else obj.get("print_duration")
                    rem_t = obj.get("remaining_time_sec")
                    if cur_t is not None:
                        c_sec = float(cur_t)
                        if c_sec > 86400:
                            c_sec /= 1000.0
                        p_data["_cur_sec"] = c_sec
                        p_data["print_time"] = _fmt_duration_hms(c_sec)
                    if rem_t is not None:
                        r_sec = float(rem_t)
                        if r_sec > 86400 * 30:
                            r_sec /= 1000.0
                        p_data["_rem_base_sec"] = r_sec
                        p_data["_rem_base_at"] = time.time()

            if "state" in res and isinstance(res["state"], str):
                found_state = res["state"].lower()

            if found_state:
                p_data["state"] = found_state


            # Compute Elegoo CC2 time_left & est_finish using native remaining_time_sec (with smooth 1s decay)
            c_sec = float(p_data.get("_cur_sec") or 0.0)
            rem_base = p_data.get("_rem_base_sec")
            rem_at = float(p_data.get("_rem_base_at") or 0.0)
            prog_pct = int(p_data.get("progress") or 0)
            if p_data.get("state") in ("printing", "paused"):
                rem_sec = 0.0
                if rem_base is not None and float(rem_base) > 0:
                    elapsed_since_sync = max(0.0, time.time() - rem_at) if rem_at > 0 else 0.0
                    rem_sec = max(0.0, float(rem_base) - elapsed_since_sync)
                elif c_sec > 0 and prog_pct > 0:
                    prog_f = prog_pct / 100.0
                    rem_sec = c_sec * (1.0 - prog_f) / prog_f
                p_data["time_left"] = _fmt_duration_hms(rem_sec)
                p_data["est_finish"] = _fmt_est_finish(rem_sec)
            else:
                p_data["_rem_base_sec"] = None
                p_data["time_left"] = "--"
                p_data["est_finish"] = "--"

        except Exception:
            pass

    mqtt_state = {"connected": False, "last_reply": 0}

    def on_disconnect(*args, **kwargs):
        mqtt_state["connected"] = False

    def create_and_connect():
        try:
            c = paho_mqtt.Client(client_id=client_id, callback_api_version=paho_mqtt.CallbackAPIVersion.VERSION2)
        except Exception:
            c = paho_mqtt.Client(client_id=client_id)
        c.username_pw_set("elegoo", access_code)
        c.on_connect = on_connect
        c.on_disconnect = on_disconnect
        c.on_message = on_message
        c.connect("10.0.100.82", 1883, keepalive=15)
        c.loop_start()
        return c

    client = None
    last_poll = 0
    last_reg = 0

    while True:
        now = time.time()
        el_state = printer_monitor_state["printers"]["elegoo_cc2"]
        stale = (now - el_state.get("last_seen", 0) > STALE_AFTER)

        if client is None or not mqtt_state["connected"] or not client.is_connected() or (stale and now - last_reg >= REREGISTER_AFTER):
            try:
                if client is not None:
                    try:
                        client.loop_stop()
                        client.disconnect()
                    except Exception:
                        pass
                client = create_and_connect()
                mqtt_state["connected"] = True
                time.sleep(0.3)
                do_register(client)
                time.sleep(0.3)
                request_sync(client)
                last_reg = now
                last_poll = now
            except Exception:
                client = None
                mqtt_state["connected"] = False
                el_state["online"] = False
                el_state["state"] = "offline"
                time.sleep(3)
                continue

        # The printer can forget our registration while its broadcasts keep arriving. It then ignores
        # our status requests, and any quiet spell reads as "offline". Register again, same connection.
        if now - max(mqtt_state["last_reply"], last_reg) >= REREGISTER_AFTER:
            last_reg = now
            do_register(client)

        if now - last_poll >= POLL_EVERY:
            last_poll = now
            request_sync(client)

        if stale:
            el_state["online"] = False
            el_state["state"] = "offline"

        time.sleep(2)

def _printer_monitor_worker():
    while True:
        if printer_monitor_state["monitoring_enabled"]:
            # 1. Snapmaker U1 Polling
            sm = printer_monitor_state["printers"]["snapmaker_u1"]
            try:
                # Query print status, bed, display, and all four extruders
                u1_url = f"http://{sm['ip']}:{sm['port']}/printer/objects/query?print_stats&heater_bed&display_status&extruder&extruder1&extruder2&extruder3"
                req_u1 = urllib.request.Request(u1_url, headers={"User-Agent": "OPiDashboard/1.0"})
                with urllib.request.urlopen(req_u1, timeout=3.0) as resp:
                    res_json = json.loads(resp.read().decode("utf-8"))
                    st = res_json.get("result", {}).get("status", {})
                
                sm["online"] = True
                sm["last_seen"] = time.time()

                if "print_stats" in st:
                    ps = st["print_stats"]
                    sm["state"] = ps.get("state", "standby")
                    p_dur = float(ps.get("print_duration") or 0.0)
                    sm["print_time"] = _fmt_duration_hms(p_dur) if p_dur > 0 else "--"
                    fname = str(ps.get("filename") or "").strip()
                    if fname and sm.get("_cached_fname") != fname:
                        try:
                            m_url = f"http://{sm['ip']}:{sm['port']}/server/files/metadata?filename={urllib.parse.quote(fname)}"
                            with urllib.request.urlopen(m_url, timeout=2.0) as m_resp:
                                m_data = json.loads(m_resp.read().decode("utf-8")).get("result", {})
                                sm["_cached_fname"] = fname
                                sm["_cached_est_sec"] = float(m_data.get("estimated_time") or 0.0)
                        except Exception:
                            pass
                if "heater_bed" in st:
                    sm["bed_temp"] = float(st["heater_bed"].get("temperature", 0.0))
                    sm["bed_target"] = float(st["heater_bed"].get("target", 0.0))
                if "display_status" in st:
                    prog_raw = float(st["display_status"].get("progress", 0.0))
                    sm["progress"] = int(prog_raw * 100)
                    p_dur = float(st.get("print_stats", {}).get("print_duration") or 0.0)
                    est_sec = float(sm.get("_cached_est_sec") or 0.0)
                    if str(sm.get("state", "")).lower() in ("printing", "paused"):
                        rem_sm = 0.0
                        if est_sec > 0 and p_dur > 0:
                            rem_sm = max(0.0, est_sec - p_dur)
                        elif prog_raw > 0.01 and p_dur > 0:
                            rem_sm = max(0.0, p_dur * (1.0 - prog_raw) / prog_raw)
                        sm["time_left"] = _fmt_duration_hms(rem_sm)
                        sm["est_finish"] = _fmt_est_finish(rem_sm)
                    else:
                        sm["time_left"] = "--"
                        sm["est_finish"] = "--"

                t_temps = {}
                for i, t_name in enumerate(["extruder", "extruder1", "extruder2", "extruder3"]):
                    if t_name in st and isinstance(st[t_name], dict):
                        t_temps[f"T{i}"] = {
                            "temp": float(st[t_name].get("temperature", 0.0)),
                            "target": float(st[t_name].get("target", 0.0))
                        }
                sm["toolheads"] = t_temps
                if "T0" in t_temps:
                    sm["extruder_temp"] = t_temps["T0"]["temp"]
                    sm["extruder_target"] = t_temps["T0"]["target"]

            except Exception as e:
                # Fallback to direct extruder query if combo query failed
                try:
                    f_url = f"http://{sm['ip']}:{sm['port']}/printer/objects/query?extruder&extruder1&extruder2&extruder3"
                    f_req = urllib.request.Request(f_url, headers={"User-Agent": "OPiDashboard/1.0"})
                    with urllib.request.urlopen(f_req, timeout=2.5) as f_resp:
                        f_st = json.loads(f_resp.read().decode("utf-8")).get("result", {}).get("status", {})
                    t_temps = {}
                    for i, t_name in enumerate(["extruder", "extruder1", "extruder2", "extruder3"]):
                        if t_name in f_st and isinstance(f_st[t_name], dict):
                            t_temps[f"T{i}"] = {
                                "temp": float(f_st[t_name].get("temperature", 0.0)),
                                "target": float(f_st[t_name].get("target", 0.0))
                            }
                    if t_temps:
                        sm["toolheads"] = t_temps
                        sm["online"] = True
                        sm["last_seen"] = time.time()
                except Exception as ex:
                    print(f"[Snapmaker] Telemetry error: {e} | Fallback error: {ex}")
                    sm["online"] = False
                    sm["state"] = "offline"
                    for _oct in range(2, 255):
                        _cand = f"10.0.100.{_oct}"
                        try:
                            with socket.socket() as _s:
                                _s.settimeout(0.08)
                                if _s.connect_ex((_cand, sm["port"])) == 0:
                                    sm["ip"] = _cand
                                    logger.info(f"[Snapmaker] Auto-discovered Moonraker at {_cand}:{sm['port']}")
                                    break
                        except Exception:
                            pass

            # 2. Check Elegoo heartbeat timeout (35s grace so idle MQTT pauses don't flicker state)
            el = printer_monitor_state["printers"]["elegoo_cc2"]
            if time.time() - el.get("last_seen", 0) > 35:
                el["online"] = False
                el["state"] = "offline"

            # 3. Safety Interlock & Shutdown Rule Evaluation (requires transition from active print)
            now = time.time()
            for p_key in ["snapmaker_u1", "elegoo_cc2"]:
                rule = printer_monitor_state["shutdown_rules"].get(p_key, {})
                printer = printer_monitor_state["printers"].get(p_key, {})

                if rule.get("enabled") and rule.get("tuya_device_id"):
                    st_lower = str(printer.get("state", "")).lower()
                    toolheads = printer.get("toolheads", {})
                    if toolheads:
                        max_ext = max([th["temp"] for th in toolheads.values()] + [0.0])
                        max_ext_target = max([th["target"] for th in toolheads.values()] + [0.0])
                    else:
                        max_ext = float(printer.get("extruder_temp", 999.0))
                        max_ext_target = float(printer.get("extruder_target", 0.0))

                    if st_lower in ["printing", "paused", "busy"] or max_ext_target > 0.0 or max_ext > 65.0:
                        if not rule.get("saw_active_print"):
                            rule["saw_active_print"] = True
                            rule["shutdown_scheduled_at"] = None
                            save_printer_settings()
                        elif st_lower in ["printing", "paused", "busy"] and rule.get("shutdown_scheduled_at") is not None:
                            rule["shutdown_scheduled_at"] = None
                            save_printer_settings()
                        continue

                    is_complete = bool(rule.get("saw_active_print")) and (
                        st_lower in ["complete", "completed", "finished", "stopped", "done", "success", "standby", "idle", "ready"]
                    )
                    temp_safe = (0.0 <= max_ext <= float(rule.get("temp_threshold", 50.0)))

                    if is_complete and (temp_safe or rule.get("shutdown_scheduled_at") is not None):
                        if rule.get("shutdown_scheduled_at") is None:
                            raw_offset = rule.get("offset_minutes") if rule.get("offset_minutes") is not None else rule.get("delay_minutes", 3)
                            delay_sec = max(0, int(raw_offset)) * 60
                            rule["shutdown_scheduled_at"] = now + delay_sec
                            save_printer_settings()
                            logger.info(f"[PrinterMonitor] {printer.get('name')} finished & cooled ({max_ext}C <= {rule.get('temp_threshold')}C, state={st_lower}). Shutdown armed in {delay_sec}s.")
                        if now >= rule["shutdown_scheduled_at"]:
                            logger.info(f"[PrinterMonitor] Executing shutdown on {printer.get('name')} switch ({rule.get('tuya_device_id')})...")
                            ok_off = _trigger_tuya_poweroff(rule.get("tuya_device_id"), state=False)
                            if ok_off:
                                rule["saw_active_print"] = False
                                rule["shutdown_scheduled_at"] = None
                                save_printer_settings()
                            else:
                                logger.error(f"[PrinterMonitor] Tuya power-off failed for {printer.get('name')}, retrying next cycle...")
                else:
                    rule["saw_active_print"] = False
                    rule["shutdown_scheduled_at"] = None

        time.sleep(3)

# Start background monitoring daemons
threading.Thread(target=_printer_monitor_worker, daemon=True).start()
threading.Thread(target=_elegoo_mqtt_worker, daemon=True).start()
threading.Thread(target=ruijie_control.run, args=(_ruijie_view,), name='Ruijie', daemon=True).start()

# Obico (failure detection on the NAS) runs only while a printer is on; see obico_power.py
def _obico_alert(title, message):
    route.send("printer", f"\u26a0\ufe0f {title}", message, spoken=f"{title}. {message}", priority=4)

obico = obico_power.ObicoPower(
    printers_online=lambda: any(p["online"] for p in printer_monitor_state["printers"].values()),
    monitoring_enabled=lambda: printer_monitor_state["monitoring_enabled"],
    notify=_obico_alert,
    settings_file=os.path.join(BASE_DIR, "config/obico_power.json"),
    ssh=obico_power.make_ssh(NAS_IP, NAS_USER, NAS_SSH_KEY),
    http_ready=obico_power.make_http_ready(f"http://{NAS_IP}:3334/"),
)
obico.start()

# Timelapse videos: copied printer -> NAS, gallery on each printer card. See printer_videos.py.
printer_videos_sync = printer_videos.PrinterVideos(
    get_printer=lambda key: printer_monitor_state["printers"].get(key),
    state_file=os.path.join(BASE_DIR, "data/printer_videos.json"),
)
printer_videos_sync.start()

@app.route('/api/printer_videos/status', methods=['GET'])
def api_printer_videos_status():
    data = printer_videos_sync.status()
    data["is_admin"] = session.get('user_role') == 'admin'
    return jsonify(data)

@app.route('/api/printer_videos/sync', methods=['POST'])
def api_printer_videos_sync():
    printer_videos_sync.trigger()
    return jsonify({"success": True, "message": "Checking the printers for new videos"})

@app.route('/api/printer_videos/delete', methods=['POST'])
def api_printer_videos_delete():
    data = request.get_json(silent=True) or {}
    ok, msg = printer_videos_sync.delete_saved(data.get("printer"), data.get("name"))
    if not ok:
        logger.error(f"[PRINTER-VIDEOS] delete failed: {msg}")
        return jsonify({"success": False, "error": "Could not delete the video"}), 400
    return jsonify({"success": True})

@app.route('/api/printers/obico-mode', methods=['POST'])
def api_printers_obico_mode():
    try:
        obico.set_mode((request.get_json(silent=True) or {}).get("mode"))
    except ValueError as e:
        return jsonify({"success": False, "error": str(e)}), 400
    except OSError as e:
        logger.error(f"[ObicoPower] Could not save mode: {e}")
        return jsonify({"success": False, "error": "Could not save the setting"}), 500
    return jsonify({"success": True, "obico": obico.status()})

@app.route('/api/printers/power-on', methods=['POST'])
def api_printers_power_on():
    data = request.get_json(silent=True) or {}
    p_key = data.get("printer_key")
    if p_key not in printer_monitor_state["shutdown_rules"]:
        return jsonify({"success": False, "error": "Unknown printer key"}), 400
    rule = printer_monitor_state["shutdown_rules"][p_key]
    dev_id = rule.get("tuya_device_id") or rule.get("device_id")
    if not dev_id:
        return jsonify({"success": False, "error": "No Tuya smart switch linked to this printer"}), 400
    ok = _trigger_tuya_poweroff(dev_id, state=True)
    if ok:
        obico.printer_power_on()
        return jsonify({"success": True, "message": "Power-on command sent"})
    return jsonify({"success": False, "error": "Failed to send Tuya power-on command"}), 502

@app.route('/api/printers/power-off', methods=['POST'])
def api_printers_power_off():
    data = request.get_json(silent=True) or {}
    p_key = data.get("printer_key")
    if p_key not in printer_monitor_state["shutdown_rules"]:
        return jsonify({"success": False, "error": "Unknown printer key"}), 400
    printer = printer_monitor_state["printers"].get(p_key, {})
    st_lower = str(printer.get("state", "")).lower()
    toolheads = printer.get("toolheads", {})
    if toolheads:
        max_ext = max([float(th.get("temp", 0.0)) for th in toolheads.values()] + [0.0])
        max_target = max([float(th.get("target", 0.0)) for th in toolheads.values()] + [0.0])
    else:
        max_ext = float(printer.get("extruder_temp", 0.0) or 0.0)
        max_target = float(printer.get("extruder_target", 0.0) or 0.0)
    if st_lower in ["printing", "paused", "busy"] or max_target > 0.0 or max_ext > 65.0:
        return jsonify({"success": False, "error": f"Safety Lock: Printer is busy or hotend is {max_ext:.0f}C"}), 409
    rule = printer_monitor_state["shutdown_rules"][p_key]
    dev_id = rule.get("tuya_device_id") or rule.get("device_id")
    if not dev_id:
        return jsonify({"success": False, "error": "No Tuya smart switch linked to this printer"}), 400
    ok = _trigger_tuya_poweroff(dev_id, state=False)
    if ok:
        rule["saw_active_print"] = False
        rule["shutdown_scheduled_at"] = None
        save_printer_settings()
        return jsonify({"success": True, "message": "Power-off command sent"})
    return jsonify({"success": False, "error": "Failed to send Tuya power-off command"}), 502

# Ensure printer_monitor_state & DEVICES_FILE are always defined
if "DEVICES_FILE" not in globals():
    DEVICES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "devices.json")

@app.route('/api/printers/camera/<printer_key>', methods=['GET'])
def api_printer_camera_frame(printer_key):
    source = request.args.get("source", "builtin").strip().lower()
    try:
        if printer_key == "snapmaker_u1":
            sm_ip = printer_monitor_state["printers"]["snapmaker_u1"].get("ip", "10.0.100.85")
            req = urllib.request.Request(f"http://{sm_ip}/webcam/snapshot.jpg", headers={"User-Agent": "OPiDashboard/1.0"})
            with urllib.request.urlopen(req, timeout=2.5) as resp:
                img_bytes = resp.read()
            r = make_response(img_bytes)
            r.headers["Content-Type"] = "image/jpeg"
            r.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
            return r

        elif printer_key == "elegoo_cc2":
            if source == "tapo":
                if away := _tapo_not_here():
                    return away
                os.environ["OPENCV_FFMPEG_CAPTURE_OPTIONS"] = "rtsp_transport;tcp"
                cap = cv2.VideoCapture(TAPO_RTSP_SUB, cv2.CAP_FFMPEG)
                ok, frame = cap.read()
                cap.release()
                if not ok or frame is None:
                    return jsonify({"status": "error", "message": "Tapo camera unreachable"}), 503
                _, buf = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 75])
                r = make_response(buf.tobytes())
                r.headers["Content-Type"] = "image/jpeg"
                r.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
                return r
            else:
                el_ip = printer_monitor_state["printers"]["elegoo_cc2"].get("ip", "10.0.100.82")
                req = urllib.request.Request(f"http://{el_ip}:8080/video", headers={"User-Agent": "OPiDashboard/1.0"})
                with urllib.request.urlopen(req, timeout=3.0) as resp:
                    buf = b""
                    while len(buf) < 524288:
                        chunk = resp.read(8192)
                        if not chunk:
                            break
                        buf += chunk
                        soi = buf.find(b"\xff\xd8")
                        if soi != -1:
                            eoi = buf.find(b"\xff\xd9", soi + 2)
                            if eoi != -1:
                                jpg = buf[soi:eoi + 2]
                                r = make_response(jpg)
                                r.headers["Content-Type"] = "image/jpeg"
                                r.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
                                return r
                return jsonify({"status": "error", "message": "No JPEG frame from Elegoo stream"}), 502

        return jsonify({"status": "error", "message": "Unknown printer"}), 400
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 502

@app.route('/api/printers/status', methods=['GET'])
def api_printers_status():
    try:
        tuya_list = []
        if os.path.exists(DEVICES_FILE):
            with open(DEVICES_FILE, "r") as df:
                raw = json.load(df)
                if isinstance(raw, list):
                    for d in raw:
                        if not isinstance(d, dict) or not d.get("id") or not str(d.get("ip", "")).strip():
                            continue
                        mapping = d.get("mapping")
                        if isinstance(mapping, dict) and mapping:
                            for dp_k, info in mapping.items():
                                if isinstance(info, dict) and info.get("type") == "Boolean":
                                    tuya_list.append({
                                        "id": f"{d['id']}_{dp_k}",
                                        "name": f"{d.get('name', 'Switch')} (Switch {dp_k})"
                                    })
                        else:
                            tuya_list.append({"id": d["id"], "name": d.get("name", "Switch")})
                elif isinstance(raw, dict):
                    tuya_list = [{"id": k, "name": (v.get("name") if isinstance(v, dict) else str(v))} for k, v in raw.items()]
        p_state = globals().get("printer_monitor_state") or {
            "monitoring_enabled": True,
            "printers": {},
            "shutdown_rules": {}
        }
        return jsonify({
            "status": "success",
            "monitoring_enabled": p_state.get("monitoring_enabled", True),
            "printers": p_state.get("printers", {}),
            "shutdown_rules": p_state.get("shutdown_rules", {}),
            "obico": obico.status(),
            "tuya_devices": tuya_list
        })
    except Exception as err:
        logger.exception("printer status failed")
        return jsonify({"status": "error", "message": str(err)}), 200

@app.route('/api/printers/toggle-monitoring', methods=['POST'])
def api_printers_toggle_monitoring():
    data = request.get_json(silent=True) or {}
    enable = data.get("enable")
    if enable is None:
        printer_monitor_state["monitoring_enabled"] = not printer_monitor_state["monitoring_enabled"]
    else:
        printer_monitor_state["monitoring_enabled"] = bool(enable)
    save_printer_settings()
    return jsonify({"status": "success", "monitoring_enabled": printer_monitor_state["monitoring_enabled"]})

@app.route('/api/printers/settings', methods=['POST'])
def api_printers_settings():
    data = request.get_json(silent=True) or {}
    p_key = data.get("printer_key")
    if p_key in printer_monitor_state["shutdown_rules"]:
        rule = printer_monitor_state["shutdown_rules"][p_key]
        if "enabled" in data:
            rule["enabled"] = bool(data["enabled"])
        if "temp_threshold" in data:
            rule["temp_threshold"] = float(data["temp_threshold"])
        if "offset_minutes" in data:
            rule["offset_minutes"] = int(data["offset_minutes"])
        if "tuya_device_id" in data:
            rule["tuya_device_id"] = str(data["tuya_device_id"])
        save_printer_settings()
        return jsonify({"status": "success", "rule": rule})
    return jsonify({"status": "error", "message": "Unknown printer key"}), 400


# ==========================================

# ==========================================

# ==========================================
# 3D PRINTERS SAFETY RULES API
# ==========================================
@app.route('/api/printers/rules', methods=['GET', 'POST'])
def api_printer_rules():
    global printer_monitor_state
    if request.method == 'POST':
        try:
            data = request.get_json(force=True) or {}
            printer_key = data.get('printer_key')
            new_rule = data.get('rule', {})
            
            def apply_rule(key, r):
                if key in printer_monitor_state["shutdown_rules"]:
                    current = printer_monitor_state["shutdown_rules"][key]
                    if "enabled" in r:
                        current["enabled"] = bool(r["enabled"])
                    if "device_id" in r or "tuya_device_id" in r:
                        dev_id = str(r.get("device_id") or r.get("tuya_device_id") or "")
                        current["tuya_device_id"] = dev_id
                        current["device_id"] = dev_id
                    if "temp_threshold" in r:
                        current["temp_threshold"] = float(r["temp_threshold"])
                    if "delay_minutes" in r or "offset_minutes" in r:
                        raw_off = r.get("delay_minutes") if r.get("delay_minutes") is not None else r.get("offset_minutes"); offset = max(0, int(raw_off)) if raw_off is not None else 3
                        current["offset_minutes"] = offset
                        current["delay_minutes"] = offset

            if printer_key:
                apply_rule(printer_key, new_rule)
            elif 'rules' in data:
                for k, v in data['rules'].items():
                    apply_rule(k, v)

            save_printer_settings()
            return jsonify({"success": True, "rules": printer_monitor_state["shutdown_rules"]})
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500

    return jsonify({"success": True, "rules": printer_monitor_state["shutdown_rules"]})

@app.route('/api/mikrotik/init_globals', methods=['GET', 'POST'])
def api_mikrotik_init_globals():
    """
    Pushes Tuya credentials and device IDs directly into MikroTik's volatile RAM
    via Paramiko SSH. Never writes secrets to /system script or disk.
    """
    target = request.values.get("target", "home")
    target_ip = MT_ROUTERS.get(target, MT_ROUTERS.get("home", MT_HOST))
    
    ros_commands = (
        f':global TuyaKey38 "{os.environ.get("ROS_TUYA_KEY_38", "")}"; '
        f':global TuyaDev38 "{os.environ.get("ROS_TUYA_DEV_38", "")}"; '
        f':global TuyaKey45 "{os.environ.get("ROS_TUYA_KEY_45", "")}"; '
        f':global TuyaDev45 "{os.environ.get("ROS_TUYA_DEV_45", "")}"; '
        f':global PushoverToken "{os.environ.get("PUSHOVER_API_TOKEN", "")}"; '
        f':global PushoverUser "{os.environ.get("PUSHOVER_USER_KEY", "")}"; '
        f':global TgBotHome "{os.environ.get("TELEGRAM_BOT_TOKEN", "")}"; '
        f':global TgChatHome "{os.environ.get("TELEGRAM_CHAT_ID", "")}"; '
        f':global OPiPass "{os.environ.get("OPI_PASS", "")}"; '
        ':log info "[OPi Push] Global credentials injected into memory.";'
    )
    
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        client.connect(target_ip, username=MT_USER, password=MT_PASS, timeout=5, key_filename=(MT_SSH_KEY if os.path.exists(MT_SSH_KEY) else None))
        _, stdout, stderr = client.exec_command(ros_commands)
        err = stderr.read().decode().strip()
        client.close()
        
        if err:
            logger.error(f"[INIT GLOBALS] MikroTik SSH error: {err}")
            return jsonify({"status": "error", "message": err}), 500
            
        logger.info("[INIT GLOBALS] Successfully pushed secrets to MikroTik volatile memory.")
        return jsonify({"status": "success", "message": "Globals pushed to MikroTik RAM."}), 200
    except Exception as e:
        logger.error(f"[INIT GLOBALS] Failed to connect: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500

def _flush_ram_on_exit():
    try:
        if hasattr(power_polling_thread, "ram_history") and power_polling_thread.ram_history:
            with open(POWER_LOG_FILE, 'w') as f:
                json.dump(power_polling_thread.ram_history, f)
    except Exception: pass
    try:
        flush_solar_pending()
    except Exception: pass
    try:
        if hasattr(jw_realtime_update, "ram_lines") and jw_realtime_update.ram_lines:
            with open(JW_LOG_FILE, 'w') as f:
                f.write("\n".join(jw_realtime_update.ram_lines) + "\n")
    except Exception: pass

atexit.register(_flush_ram_on_exit)

import atexit, signal, sys

def _flush_jw_ram_on_exit(*args):
    try:
        if hasattr(jw_realtime_update, "ram_lines") and jw_realtime_update.ram_lines:
            with open(JW_LOG_FILE, 'w') as f:
                f.write("\n".join(jw_realtime_update.ram_lines) + "\n")
    except Exception:
        pass

atexit.register(_flush_jw_ram_on_exit)
def _sigterm_handler(signum, frame):
    flush_solar_pending()
    _flush_jw_ram_on_exit()
    sys.exit(0)

signal.signal(signal.SIGTERM, _sigterm_handler)
signal.signal(signal.SIGINT, _sigterm_handler)

def _sync_jw_breaker_hardware_state():
    sw = jw_state.get("discharge_switch", "")
    if "_" not in sw:
        return
    try:
        dev_id, dp_str = sw.rsplit("_", 1)
        if not os.path.exists(DEVICES_FILE):
            return
        with open(DEVICES_FILE, "r") as df:
            devices = json.load(df)
        device = next((d for d in devices if d.get("id") == dev_id), None)
        if not device:
            return
        dev = tinytuya.OutletDevice(dev_id, device["ip"], device["key"])
        dev.set_version(float(device.get("version", 3.3)))
        dev.set_socketTimeout(4)
        status = dev.status()
        dps = status.get("dps", {}) if isinstance(status, dict) else {}
        if dp_str in dps:
            ac_is_on = bool(dps[dp_str])
            physically_discharging = not ac_is_on
            if jw_state.get("is_discharging") != physically_discharging:
                jw_state["is_discharging"] = physically_discharging
                _save_jw_settings()
                log_event(f"JW BOOT SYNC: Hardware AC Breaker DP {dp_str} is {'ON' if ac_is_on else 'OFF'} -> Resumed is_discharging={physically_discharging}.")
            else:
                logger.info(f"[JW BOOT SYNC] Confirmed hardware AC Breaker DP {dp_str} matches is_discharging={physically_discharging}")
    except Exception as e:
        logger.warning(f"[JW BOOT SYNC] Could not query Tuya breaker hardware state: {e}")

def _seed_jw_from_log_and_start_watchdog():
    try:
        if os.path.exists(JW_LOG_FILE):
            with open(JW_LOG_FILE, 'r') as f:
                lines = [l.strip() for l in f if l.strip() and not l.startswith("timestamp")]
            if lines:
                parts = lines[-1].split(",")
                if len(parts) >= 4:
                    jw_state["v"] = float(parts[1])
                    jw_state["c"] = float(parts[2])
                    jw_state["soc"] = int(float(parts[3]))
                    # Real reading time: a quick restart can act at once; old data is ignored
                    jw_state["last_bms_ts"] = datetime.strptime(parts[0], "%Y-%m-%d %H:%M:%S").timestamp()
    except Exception as e:
        logger.warning(f"[JW SEED] Could not seed last telemetry: {e}")

    # Boot: all relays were forced OFF at startup. No resume: clear the charging flags and let
    # the strict trigger (SOC <= trigger SOC, inside the window, fresh data) decide again.
    if _jw_relay_on():
        wiringpi.digitalWrite(relay_pins[jw_state["relay_num"]], wiringpi.HIGH)
    if jw_state.get("is_charging") or jw_state.get("auto_started"):
        _jw_mark_stopped()
        _jw_event("JW BOOT: charger relay OFF after restart (was charging). Waiting for the SOC trigger.")
    _jw_periodic_charge_check("boot")

    _sync_jw_breaker_hardware_state()
    if jw_state.get("is_discharging") and not jw_state.get("last_bms_ts"):
        jw_state["last_bms_ts"] = time.time()

    def _jw_stale_watchdog():
        while True:
            time.sleep(60)
            _jw_periodic_charge_check()
            try:
                if jw_state.get("is_discharging"):
                    last_ts = jw_state.get("last_bms_ts", 0)
                    # If no BMS update received for 10+ minutes while discharging, fail-safe AC breaker ON
                    if last_ts > 0 and (time.time() - last_ts) > 600:
                        sw = jw_state.get("discharge_switch", "")
                        ok = True
                        if "_" in sw:
                            dev_id, dp_str = sw.rsplit("_", 1)
                            ok = trigger_inv_tuya_device(dev_id, int(dp_str), True)
                        if ok:
                            jw_state["is_discharging"] = False
                            _save_jw_settings()
                            log_event("JW FAIL-SAFE: No ESP32 telemetry for >10 min during discharge. AC Breaker turned ON to protect NAS.")
            except Exception as we:
                logger.error(f"[JW WATCHDOG] Error: {we}")

    threading.Thread(target=_jw_stale_watchdog, daemon=True).start()

_seed_jw_from_log_and_start_watchdog()


NAS_LIFEPO4_SHUTDOWN_FILE = 'config/nas_lifepo4_shutdown.json'
_nas_low_samples = 0

def load_nas_lifepo4_shutdown():
    defaults = {
        "enabled": False,
        "trigger_voltage": 12.3,
        "trigger_soc": 15,
        "sync_before_shutdown": True,
        "stop_docker": True,
        "stop_array": True,
        "require_confirm_sample": True,
        "triggered": False
    }
    if os.path.exists(NAS_LIFEPO4_SHUTDOWN_FILE):
        try:
            with open(NAS_LIFEPO4_SHUTDOWN_FILE, 'r') as sf:
                defaults.update(json.load(sf))
        except Exception as e:
            logger.error(f"[NAS LIFEPO4] Load error: {e}")
    return defaults

def save_nas_lifepo4_shutdown(cfg):
    os.makedirs(os.path.dirname(NAS_LIFEPO4_SHUTDOWN_FILE), exist_ok=True)
    with open(NAS_LIFEPO4_SHUTDOWN_FILE, 'w') as sf:
        json.dump(cfg, sf, indent=4)

def _evaluate_nas_lifepo4_shutdown(v, soc):
    global _nas_low_samples
    cfg = load_nas_lifepo4_shutdown()
    if not cfg.get("enabled") or cfg.get("triggered"):
        _nas_low_samples = 0
        return

    v_trig = float(cfg.get("trigger_voltage") or 0.0)
    soc_trig = int(cfg.get("trigger_soc") or 0)
    hit_v = (v_trig > 0.0 and 0.0 < v <= v_trig)
    hit_soc = (soc_trig > 0 and 0 < soc <= soc_trig)

    if not (hit_v or hit_soc):
        _nas_low_samples = 0
        return

    _nas_low_samples += 1
    needed = 2 if cfg.get("require_confirm_sample", True) else 1
    if _nas_low_samples < needed:
        return

    _nas_low_samples = 0
    cfg["triggered"] = True
    save_nas_lifepo4_shutdown(cfg)

    steps = []
    if cfg.get("sync_before_shutdown", True):
        steps.append("sync")
    if cfg.get("stop_docker", True):
        steps.append("/etc/rc.d/rc.docker stop || true")
    if cfg.get("stop_array", True):
        steps.append("/usr/local/emhttp/bin/emhttp_event stop_array || true")
    if cfg.get("sync_before_shutdown", True):
        steps.append("sync")
    steps.append("/sbin/poweroff")
    remote_cmd = " ; ".join(steps)

    logger.warning(f"[NAS LIFEPO4] Threshold hit (v={v}V, soc={soc}%). Shutting down {NAS_IP}...")
    subprocess.Popen([
        "ssh", "-o", "StrictHostKeyChecking=no", "-o", "ConnectTimeout=5",
        "-i", NAS_SSH_KEY, f"{NAS_USER}@{NAS_IP}", remote_cmd
    ])

@app.route('/nas/lifepo4_shutdown', methods=['GET', 'POST'])
def nas_lifepo4_shutdown_route():
    if request.method == 'POST':
        if session.get('user_role') != 'admin':
            return jsonify({'status': 'error', 'message': 'Admin required'}), 403
        data = request.get_json(silent=True) or {}
        cfg = load_nas_lifepo4_shutdown()
        for k in ["enabled", "trigger_voltage", "trigger_soc", "sync_before_shutdown", "stop_docker", "stop_array", "require_confirm_sample", "triggered"]:
            if k in data:
                cfg[k] = data[k]
        save_nas_lifepo4_shutdown(cfg)
        return jsonify({'status': 'success', 'message': 'LiFePO4 shutdown settings saved.', 'settings': cfg})
    return jsonify({'status': 'success', 'settings': load_nas_lifepo4_shutdown()})

try:
    # The name lets the check at the bottom see it, so it is not started twice
    threading.Thread(target=monitor_fan, name='CpuFanThread', daemon=True).start()
except Exception as e:
    logger.error(f"[CPU FAN] Thread start error: {e}")

try:
    get_cctv_alarm_manager().start()
    prewarm_cctv_tts_phrases([*FIRE_PHRASES, *solar_alarms.VOICE.values()])  # a brownout may also cut the internet
except Exception as e:
    logger.error(f"[CCTV-ALARM] Manager start error: {e}")

if __name__ == '__main__':
    try:
        if not any(t.name == 'CpuFanThread' for t in threading.enumerate()):
            threading.Thread(target=monitor_fan, name='CpuFanThread', daemon=True).start()
    except Exception:
        pass
    app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)
