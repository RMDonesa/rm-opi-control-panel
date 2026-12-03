import os
import sys
import json
import time
import requests

from sems_client import DirectSEMS

system_id = os.environ.get("SEMS_SYSTEM_ID")
account = os.environ.get("SEMS_ACCOUNT")
password = os.environ.get("SEMS_PASSWORD")

print("[1] Initializing DirectSEMS...")
client = DirectSEMS(system_id=system_id, account=account, password=password)

print("[2] Attempting login...")
login_ok = client.login()
print(f"Login success: {login_ok}")

if not login_ok:
    print("FATAL: Could not login to SEMS. Exiting.")
    sys.exit(1)

print(f"Redirected base_url: {client.base_url}")
token = client.token_data.get("token")
uid = client.token_data.get("uid")
print(f"UID: {uid} | Token: {token[:8]}...")

print("[3] Fetching monitor detail with live timestamp...")
url = f"{client.base_url}/api/v1/PowerStation/GetMonitorDetailByPowerstationId"
token_header = {
    "version": "v1.0.0",
    "client": "ios",
    "language": "en",
    "timestamp": str(int(time.time() * 1000)),
    "uid": str(uid),
    "token": str(token)
}
headers = {
    "Content-Type": "application/json",
    "Accept": "application/json",
    "Token": json.dumps(token_header)
}

try:
    r = requests.post(url, json={"powerStationId": client.system_id}, headers=headers, timeout=10)
    res = r.json()
    code = res.get("code")
    msg = res.get("msg")
    print(f"Response Code: {code} ({msg})")
    data = res.get("data")
    if data:
        pf = data.get("powerflow", {})
        print("-------------------------------")
        print("PV Power:    ", pf.get("pv"))
        print("Battery:     ", pf.get("bettery"))
        print("Load:        ", pf.get("load"))
        print("Grid:        ", pf.get("grid"))
        print("Battery SOC: ", pf.get("soc"))
        print("-------------------------------")
    else:
        print("Raw response body:", res)
except Exception as e:
    print(f"Fetch failed with error: {e}")
