import os
import json
import time
import requests
from sems_client import DirectSEMS

system_id = os.environ.get("SEMS_SYSTEM_ID")
account = os.environ.get("SEMS_ACCOUNT")
password = os.environ.get("SEMS_PASSWORD")

client = DirectSEMS(system_id=system_id, account=account, password=password)
client.login()
print(f"Logged in successfully. Base URL: {client.base_url}")

endpoints = [
    "/api/v2/PowerStation/GetMonitorDetailByPowerstationId",
    "/GopsWeb/api/v2/PowerStation/GetMonitorDetailByPowerstationId",
    "/api/v1/PowerStation/GetMonitorDetailByPowerstationId"
]

# GoodWe expects token payload either as raw dict or structured JSON
headers_variants = [
    ("raw_token_data", {"Content-Type": "application/json", "Accept": "application/json", "Token": json.dumps(client.token_data)}),
    ("v2_token_struct", {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "Token": json.dumps({
            "version": "v2.1.0",
            "client": "ios",
            "language": "en",
            "timestamp": str(int(time.time() * 1000)),
            "uid": str(client.token_data.get("uid", "")),
            "token": str(client.token_data.get("token", ""))
        })
    })
]

for name, hdr in headers_variants:
    print(f"\n--- Testing Header Mode: {name} ---")
    for ep in endpoints:
        url = f"{client.base_url}{ep}"
        try:
            r = requests.post(url, json={"powerStationId": client.system_id}, headers=hdr, timeout=10)
            res = r.json()
            code = res.get("code")
            msg = res.get("msg")
            print(f"[{code}] {ep} -> {msg}")
            data = res.get("data")
            if data and isinstance(data, dict):
                pf = data.get("powerflow", {})
                if pf:
                    print(f"    --> LIVE DATA: PV={pf.get('pv')} | Batt={pf.get('bettery')} (Status: {pf.get('betteryStatus')}) | Load={pf.get('load')}")
        except Exception as e:
            print(f"[ERR] {ep} -> {e}")
