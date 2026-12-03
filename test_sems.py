import os
import json
from sems_client import DirectSEMS

client = DirectSEMS(
    system_id=os.environ.get("SEMS_SYSTEM_ID"),
    account=os.environ.get("SEMS_ACCOUNT"),
    password=os.environ.get("SEMS_PASSWORD")
)

data = client.get_station_data()
if data:
    pf = data.get("powerflow", {})
    print("\n--- LIVE SEMS DATA ---")
    print(f"PV Power:     {pf.get('pv')}")
    print(f"Battery:      {pf.get('bettery')} (Status: {pf.get('betteryStatus')})")
    print(f"House Load:   {pf.get('load')}")
    print(f"Grid Power:   {pf.get('grid')}")
    print(f"Battery SOC:  {pf.get('soc')}%\n")
else:
    print("Failed to pull data from SEMS.")
