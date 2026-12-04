"""Switch a Tuya DP on/off over the LAN, failing fast when the device is offline."""
import json


def tuya_on(devices_file, device_id, dp):
    """Switch a Tuya DP on locally. Returns False when offline or unknown."""
    return tuya_set(devices_file, device_id, dp, True)


def tuya_off(devices_file, device_id, dp):
    """Switch a Tuya DP off locally (speaker auto-off). Returns False when offline or unknown."""
    return tuya_set(devices_file, device_id, dp, False)


def tuya_set(devices_file, device_id, dp, on):
    try:
        import tinytuya
        with open(devices_file) as f:
            dev = next((d for d in json.load(f) if d.get("id") == device_id), None)
        if not dev or not dev.get("ip") or not dev.get("key"):
            return False
        out = tinytuya.OutletDevice(device_id, dev["ip"], dev["key"],
                                    connection_retry_limit=1, connection_retry_delay=0)
        out.set_socketTimeout(0.4)
        for v in (3.5, 3.4, 3.3, 3.1):
            try:
                out.set_version(v)
                res = out.set_status(bool(on), int(dp))
                if res and "Error" not in str(res):
                    return True
            except Exception:
                continue
    except Exception:
        pass
    return False
