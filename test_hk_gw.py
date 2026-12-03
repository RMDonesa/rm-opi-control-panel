import requests
import json

ua = "SEMS Portal/3.1.0 (iPhone; iOS 17.0; Scale/3.00)"

token_str = '{"uid":"***REMOVED***","timestamp":"1793629330827","token":"***REMOVED***","client":"semsPlusWeb","version":"","language":"en","api":"https://hk-gateway.semsportal.com/web/sems","region":"hk","uuid":"a60889d0-6756-4dfe-8117-19598e4106c2"}'

url = "https://hk-gateway.semsportal.com/web/sems/sems-plant/api/stations/device/all-status?stationId=e7a8cdd4-5761-4875-af1b-2b45be57c185"

headers = {
    "accept": "application/json, text/plain, */*",
    "currentlang": "en",
    "origin": "https://semsplus.goodwe.com",
    "referer": "https://semsplus.goodwe.com/",
    "token": token_str,
    "user-agent": ua
}

print("[*] Testing all-status endpoint on hk-gateway...")
try:
    r = requests.get(url, headers=headers, timeout=10)
    print("HTTP Status:", r.status_code)
    res = r.json()
    print("Code:", res.get("code"))
    print("Msg:", res.get("msg"))
    data = res.get("data")
    if data:
        print("Data snippet:")
        print(json.dumps(data, indent=2)[:600])
except Exception as e:
    print("Err:", e)
