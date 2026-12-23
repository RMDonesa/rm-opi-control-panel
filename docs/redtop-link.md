# Link to the Redtop OPi

**To do: use the Redtop OPi's Tailscale IP, `100.124.31.92`, instead of `10.0.0.40`.** It stays the same wherever that device is plugged in and does not depend on advertised routes.

| File | Setting | Now | Change to |
| --- | --- | --- | --- |
| `hotspot_sync.py` | `PEER_IP` | `10.0.0.40` | `100.124.31.92` |
| `generate_daily_codes.py` | `REDTOP_OPI_URL` | `http://10.0.0.40:5000/...` | `http://100.124.31.92:5000/...` |
| `backup_to_nas.sh` | `REDTOP_IPS` | tries both | optional: Tailscale IP first |

## Do not change it yet
As of 2026-12-23 the Redtop OPi is at the owner's home with a hotspot user list from 2026-11-11. Home cannot reach `10.0.0.40`, which keeps that list out. With the new address, the next `--consolidate` would read it, and `--provision` could add deleted users back to the home MikroTik.

Change it after the device is back at Redtop and its list has been refreshed and checked. The steps are in the `redtop-opi` project, `docs/JOBS-AND-ADDRESSES.md`. Its own sync jobs are off until then.

## Keep as it is
- The Redtop MikroTik stays `10.0.0.1`. It does not run Tailscale; home reaches it through the route the Redtop OPi advertises. While that device is away from Redtop, this route does not work.
- The Redtop OPi now calls home at `100.72.80.124`. It sends no device token yet, so keep `SYNC` in `DEVICE_TOKEN_GRACE` (see `device-tokens.md`).
