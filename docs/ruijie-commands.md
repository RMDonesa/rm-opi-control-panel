# Ruijie commands (read from the routers' own web pages, 2026-12-31)

Setup: the EW5100BE-PRO is the master and also lists the RAP52-OD. The dashboard talks only to the master.
All calls: `POST /cgi-bin/luci/api/cmd?auth=<sid>`, body `{"method": ..., "params": {"module": ..., "device": "pc", "data": ...}}`.

| Action | Method | Module | Data | State |
|---|---|---|---|---|
| Access points | `devSta.get` | `ap_list` | none | used |
| Users | `devSta.get` | `user_list` | `{"devType":"all","dataType":"timely"}` | used |
| Reboot one device | `devSta.set` | `devReboot` | `{"sn":["<serial>"]}` (some pages add `"reboot":"true"`) | works on the RAP52-OD (2026-12-31); **not tested on the master** |
| Block a Wi-Fi user | `acConfig.add` | `wirelessMacFilter` | `{"mac","name","type":"deny"}` | works (2026-12-31) |
| Unblock | `acConfig.del` | `wirelessMacFilter` | `{"macList":["<mac>"],"type":"deny"}` | works (2026-12-31) |

- The page's command table writes these as `dev_sta set` and `ac_config add/del`; its own map turns them into the method names above.
- There is no plain kick for normal users. Reconnect = block, wait 15 seconds, unblock (`ruijie_actions.py`).
- Moving a device: `devSta.get` `forceRoam` exists in the master's command table, but no page uses it and its data is unknown. **Do not guess it**: it may move every device.
- Automatic roaming is on (`acConfig.get` `roam`): a device is steered below about -70 dBm when the other access point is 10 dB better.
- The router does not tell a device's signal at the other access point; `ruijie_seen.py` remembers an average of recent readings.
- `kicksta_rssilow` is a weak-signal limit, not a kick. `apPortalKickSta` is on the login-portal page only. `kickOnlineUser` is not used by any page searched.
- Tested 2026-12-31: a block disconnects one device without touching the others, and it is back within about 30 seconds.
- After the RAP52-OD restarted, its 6 users stayed on the master, some with a weak signal. Reconnect moved the solar module back (-77 to -55 dBm).
- Unknown: what a restart of the master does to the other access point and its users.
- Wired users cannot be blocked this way. Keep a protected list: many users are smart-home devices.
