import os
import time
import json
import hashlib
import base64
import requests
from datetime import datetime


def energy_kwh(points):
    """Integrate [('YYYY-mm-dd HH:MM:SS', kW), ...]; gaps over 15 minutes are skipped."""
    total, prev = 0.0, None
    for stamp, kw in points:
        t = datetime.strptime(stamp, "%Y-%m-%d %H:%M:%S")
        if prev and 0 < (t - prev[0]).total_seconds() <= 900:
            total += (kw + prev[1]) / 2 * (t - prev[0]).total_seconds() / 3600
        prev = (t, kw)
    return total


class DirectSEMS:
    def __init__(self, system_id, account, password):
        self.system_id = system_id
        self.account = account
        self.password = password
        self.token_data = None
        self.token_time = 0
        self.inverter_sn = "58000ESC259L0084"
        self.battery_dev_id = os.environ.get("SEMS_BATTERY_DEV_ID", "")
        self.user_agent = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.5 Mobile/15E148 Safari/604.1"

    def login(self):
        login_url = "https://semsplus.goodwe.com/web/sems/sems-user/api/v1/auth/cross-login"
        pwd_md5 = hashlib.md5(self.password.encode()).hexdigest()
        pwd_b64 = base64.b64encode(pwd_md5.encode()).decode()

        payload = {
            "account": self.account,
            "pwd": pwd_b64,
            "agreement": 1,
            "isLocal": False,
            "isChinese": False
        }

        headers = {
            "accept": "application/json, text/plain, */*",
            "content-type": "application/json",
            "origin": "https://semsplus.goodwe.com",
            "referer": "https://semsplus.goodwe.com/",
            "currentlang": "en",
            "neutral": "0",
            "token": json.dumps({"uid": "", "timestamp": 0, "token": "", "client": "semsPlusWeb", "version": "", "language": "en"}),
            "user-agent": self.user_agent
        }

        try:
            r = requests.post(login_url, json=payload, headers=headers, timeout=12)
            res = r.json()
            if res.get("code") == "00000" and res.get("data"):
                self.token_data = res.get("data")
                self.token_time = time.time()
                return True
        except Exception:
            pass
        return False

    def _get_headers(self):
        tok_header = {
            "uid": self.token_data.get("uid"),
            "timestamp": str(int(time.time() * 1000)),
            "token": self.token_data.get("token"),
            "client": "semsPlusWeb",
            "version": "",
            "language": "en",
            "api": "https://hk-gateway.semsportal.com/web/sems",
            "region": "hk",
            "uuid": self.token_data.get("uuid", "")
        }
        return {
            "accept": "application/json, text/plain, */*",
            "content-type": "application/json",
            "origin": "https://semsplus.goodwe.com",
            "referer": "https://semsplus.goodwe.com/",
            "token": json.dumps(tok_header),
            "user-agent": self.user_agent
        }

    def _signed_headers(self):
        headers = self._get_headers()
        ms = round(time.time() * 1000)
        uid, tok = self.token_data.get("uid", ""), self.token_data.get("token", "")
        sig = hashlib.sha256(f"{ms}@{uid}@{tok}".encode()).hexdigest()
        headers["X-Signature"] = base64.b64encode(f"{sig}@{ms}".encode()).decode()
        return headers

    def _post_sems(self, path, body, params=None, timeout=20, retry=True):
        if (not self.token_data or time.time() - self.token_time > 1800) and not self.login():
            return None
        url = f"https://hk-gateway.semsportal.com/web/sems{path}"
        res = requests.post(url, params=params, json=body, headers=self._signed_headers(), timeout=timeout).json()
        if res.get("code") in ("C0602", "100002") and retry:
            self.token_data = None
            return self._post_sems(path, body, params=params, timeout=timeout, retry=False)
        return res.get("data") if res.get("code") in ("0", "00000") else None

    def get_station_data(self, retry=True):
        if not self.token_data or (time.time() - self.token_time > 1800):
            if not self.login():
                return None

        headers = self._get_headers()

        # 1. Power Flow Data
        today_str = time.strftime("%Y-%m-%d")
        flow_url = "https://hk-gateway.semsportal.com/web/sems/sems-plant/api/v1/hems/power/statisticsAndPreV2"
        flow_body = {
            "stationId": self.system_id,
            "items": ["pSystem", "soc", "pBat", "pConsum", "pGrid"],
            "timeScale": 1,
            "timeZone": -8,
            "startTime": f"{today_str} 00:00:00",
            "endTime": f"{today_str} 23:59:59"
        }

        metrics = {}
        e_day = 0.0
        try:
            r = requests.post(flow_url, json=flow_body, headers=headers, timeout=12)
            res = r.json()
            if res.get("code") == "00000":
                dl = (res.get("data") or {}).get("dataList", [])
                for entry in dl:
                    item_name = entry.get("item")
                    pts = entry.get("powerData", [])
                    if item_name == "pSystem":
                        e_day = energy_kwh([(q["tp"], float(q["power"])) for q in pts if q.get("power") is not None])
                    val = 0.0
                    for pt in reversed(pts):
                        p = pt.get("power")
                        if p is not None:
                            val = float(p)
                            break
                        if item_name == "pGrid":
                            # In GoodWe pGrid: discharge/buy is import from grid (positive to load)
                            # charge/sell is export to grid
                            if "discharge" in pt and pt["discharge"] is not None:
                                val = abs(float(pt["discharge"]))
                                break
                            if "buy" in pt and pt["buy"] is not None:
                                val = abs(float(pt["buy"]))
                                break
                            if "charge" in pt and pt["charge"] is not None:
                                val = -abs(float(pt["charge"]))
                                break
                            if "sell" in pt and pt["sell"] is not None:
                                val = -abs(float(pt["sell"]))
                                break
                        else:
                            if "discharge" in pt and pt["discharge"] is not None:
                                val = -abs(float(pt["discharge"]))
                                break
                            if "charge" in pt and pt["charge"] is not None:
                                val = abs(float(pt["charge"]))
                                break
                    metrics[item_name] = val
            elif res.get("code") in ["C0602", "100002"]:
                self.token_data = None
                return self.get_station_data(retry=False) if retry else None
        except Exception:
            pass

        if "pSystem" not in metrics:
            return None  # a failed call is a gap, not 0 W

        pv_kw = metrics.get("pSystem", 0.0)
        load_kw = metrics.get("pConsum", 0.0)
        bat_kw = metrics.get("pBat", 0.0)
        # GoodWe pGrid convention in API: negative indicates importing from grid
        # Invert sign so grid import supplementing home load is positive
        raw_grid = metrics.get("pGrid", 0.0)
        grid_kw = -raw_grid if raw_grid != 0.0 else 0.0
        soc_val = metrics.get("soc", 0.0)

        # 2. Inverter Telemetry (Chamber temp, AC V/I, PV strings, backup)
        inv_factors = {}
        try:
            inv_url = f"https://hk-gateway.semsportal.com/web/sems/sems-plant/api/equipments/{self.inverter_sn}/telemetry?deviceType=INVERTER&pwId={self.system_id}"
            r_inv = requests.get(inv_url, headers=headers, timeout=10)
            res_inv = r_inv.json()
            if res_inv.get("code") == "00000":
                for group in res_inv.get("data", []):
                    for f in group.get("factors", []):
                        inv_factors[f.get("code")] = f.get("data")
        except Exception:
            pass

        # 3. Battery System Telemetry (BMS temp, battery V/A, SOH, discharge limit)
        bat_factors = {}
        try:
            bat_url = f"https://hk-gateway.semsportal.com/web/sems/sems-plant/api/equipments/{self.battery_dev_id}/telemetry?deviceType=BAT_SYS&pwId={self.system_id}"
            r_bat = requests.get(bat_url, headers=headers, timeout=10)
            res_bat = r_bat.json()
            if res_bat.get("code") == "00000":
                for group in res_bat.get("data", []):
                    for f in group.get("factors", []):
                        bat_factors[f.get("code")] = f.get("data")
        except Exception:
            pass

        # Parse extracted values
        inv_temp = float(inv_factors.get("Temperature") or 0.0)
        vac = float(inv_factors.get("Vac") or 0.0)
        iac = float(inv_factors.get("Iac") or 0.0)
        backup_pwr = float(inv_factors.get("pBackup") or 0.0) * 1000.0  # kW to W
        
        pv1_v = float(inv_factors.get("MPPT-1:Vpv") or inv_factors.get("PV-1:Vstr") or 0.0)
        pv1_c = float(inv_factors.get("MPPT-1:Ipv") or inv_factors.get("PV-1:Istr") or 0.0)
        pv2_v = float(inv_factors.get("MPPT-2:Vpv") or inv_factors.get("PV-2:Vstr") or 0.0)
        pv2_c = float(inv_factors.get("MPPT-2:Ipv") or inv_factors.get("PV-2:Istr") or 0.0)

        batt_v = float(bat_factors.get("voltage") or 0.0)
        batt_c = float(bat_factors.get("a") or 0.0)
        bms_temp = float(bat_factors.get("batSysTemp") or 0.0)
        soh_str = f"{bat_factors.get('soh', '100')}%"
        if "%" not in soh_str:
            soh_str += "%"
        discharge_limit = float(bat_factors.get("aMaxDischar") or 225.0)

        if soc_val == 0.0 and bat_factors.get("soc"):
            soc_val = float(bat_factors.get("soc"))

        return {
            "inverter": [
                {
                    "sn": self.inverter_sn,
                    "name": "Inverter 1",
                    "status": 1,
                    "tempperature": inv_temp,
                    "d": {
                        "vac1": vac,
                        "output_current": f"{iac} A",
                        "fac1": 0.0,  # SEMS+ telemetry has no frequency
                        "eDay": round(e_day, 1),
                        "innerTemp": inv_temp,
                        "soc": f"{soc_val}%",
                        "soh": soh_str,
                        "vpv1": pv1_v,
                        "ipv1": pv1_c,
                        "vpv2": pv2_v,
                        "ipv2": pv2_c,
                        "vbatt": batt_v,
                        "ibatt": batt_c,
                        "bms_discharge_limit": discharge_limit
                    },
                    "invert_full": {
                        "more_batterys": [{"bms_temperature": bms_temp}],
                        "pbackup": backup_pwr
                    }
                }
            ],
            "powerflow": {
                "pv": f"{round(pv_kw * 1000.0, 1)}(W)",
                "bettery": f"{round(abs(bat_kw) * 1000.0, 1)}(W)",
                "battery": f"{round(abs(bat_kw) * 1000.0, 1)}(W)",
                "betteryStatus": -1 if bat_kw > 0 else (1 if bat_kw < 0 else 0),
                "load": f"{round(load_kw * 1000.0, 1)}(W)",
                "grid": f"{round(grid_kw * 1000.0, 1)}(W)",
                "soc": str(round(soc_val, 1))
            }
        }

    def get_day_curve(self, day):
        """One past day as {'pSystem': [(stamp, kW)], 'soc': ..., 'pBat': ...}; GoodWe keeps about 7 weeks.
        pBat follows the raw API sign: positive = discharging."""
        if not self.token_data and not self.login():
            return {}
        body = {"stationId": self.system_id, "items": ["pSystem", "soc", "pBat"], "timeScale": 1, "timeZone": -8,
                "startTime": f"{day} 00:00:00", "endTime": f"{day} 23:59:59"}
        r = requests.post("https://hk-gateway.semsportal.com/web/sems/sems-plant/api/v1/hems/power/statisticsAndPreV2",
                          json=body, headers=self._get_headers(), timeout=20).json()
        return {e.get("item"): e.get("powerData", []) for e in (r.get("data") or {}).get("dataList", [])}

    def get_station_info(self):
        """Station metadata including createTime (install date)."""
        return self._post_sems("/sems-plant/api/app/v2/stations/basic/info", {}, params={"stationId": self.system_id}) or {}

    def get_alarms(self, start_date, end_date, page_size=50, max_pages=20):
        """Paginated alarm history for [start_date, end_date] ('YYYY-MM-DD')."""
        out, page = [], 1
        while page <= max_pages:
            data = self._post_sems("/sems-alarm/api/v2/alarm/page", {
                "pageIndex": page, "pageSize": page_size, "stationIds": [self.system_id],
                "startTime": f"{start_date} 00:00:00", "endTime": f"{end_date} 23:59:59",
            })
            if not isinstance(data, dict):
                break
            rows = data.get("dataList") or []
            out.extend(rows)
            total = int(data.get("total") or 0)
            if not rows or len(out) >= total:
                break
            page += 1
        return out

    def get_daily_stats(self, start_date, end_date):
        """Daily energy totals (kWh) within a single calendar year: PV, load, self-use, grid, battery."""
        items = ["proSystemTotalStats", "proConsumStats", "proSelfConsumStats",
                 "proPurchaseStats", "proGridStats", "proCharStats", "proDischarStats"]
        data = self._post_sems("/sems-plant/api/stations/statistics", {
            "stationId": self.system_id, "isReport": False, "dimension": "day", "items": items,
            "startTime": f"{start_date} 00:00:00", "endTime": f"{end_date} 23:59:59",
        })
        return (data or {}).get("dataList") or []
