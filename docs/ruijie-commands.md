# Ruijie commands (read from the routers' own web pages, 2026-12-31)

Setup: the EW5100BE-PRO is the master and also lists the RAP52-OD. The dashboard talks only to the master.
All calls: `POST /cgi-bin/luci/api/cmd?auth=<sid>`, body `{"method": ..., "params": {"module": ..., "device": "pc", "data": ...}}`.

| Action | Method | Module | Data | State |
|---|---|---|---|---|
| Access points | `devSta.get` | `ap_list` | none | used |
| Users | `devSta.get` | `user_list` | `{"devType":"all","dataType":"timely"}` | used |
| Reboot one device | `devSta.set` | `devReboot` | `{"sn":["<serial>"]}` (some pages add `"reboot":"true"`) | built, **not tested on the router** |
| Block a Wi-Fi user | `acConfig.add` | `wirelessMacFilter` | `{"mac","name","type":"deny"}` | built, **not tested on the router** |
| Unblock | `acConfig.del` | `wirelessMacFilter` | `{"macList":["<mac>"],"type":"deny"}` | built, **not tested on the router** |

- The page's command table writes these as `dev_sta set` and `ac_config add/del`; its own map turns them into the method names above.
- There is no plain kick for normal users. Reconnect = block, wait 15 seconds, unblock (`ruijie_actions.py`).
- Moving a device: `devSta.get` `forceRoam` exists in the master's command table, but no page uses it and its data is unknown. **Do not guess it**: it may move every device.
- Automatic roaming is on (`acConfig.get` `roam`): a device is steered below about -70 dBm when the other access point is 10 dB better.
- The router does not tell a device's signal at the other access point; `ruijie_seen.py` remembers the last one.
- `kicksta_rssilow` is a weak-signal limit, not a kick. `apPortalKickSta` is on the login-portal page only. `kickOnlineUser` is not used by any page searched.
- Unknown: whether a block disconnects at once, whether it also applies on the slave access point, and how long a reboot takes.
- Wired users cannot be blocked this way. Keep a protected list: many users are smart-home devices.
