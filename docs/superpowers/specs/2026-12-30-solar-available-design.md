# Available solar while throttled

**Why:** with a full battery and zero export, the inverter only takes what the house uses, so the dashboard
hides how much more the panels could give. Owner approved the display and the approach on 2026-12-30.

## What it shows
- Home and Solar tab, only while throttled: `Limited: battery full. Could give ~4.8 kW (3.9-5.6). ~3.9 kW spare`.
- Solar graph: dashed "Available (W)" line, drawn only while throttled.
- Load advisor: its safe spare is the low end of this estimate, less the usual drop over the next hour, minus the house load.
- Not throttled, or battery/grid helping by over 300 W: nothing shown, the output is already the limit.
- Read-only. Nothing controls the inverter.

## Approaches
1. **Panel voltage and current on the I-V curve** (owner's idea). Accurate when lightly throttled, weak when the
   house uses under about a third of what is available, because cell temperature is only estimated.
2. **Weather model alone.** Good in clear sky, misses passing clouds (all skies: 12 % typical, 80 % within 40 %).
3. **Both, weighted by how hard the inverter throttles** (built). Curve weight rises from 25 % to 100 % as
   output goes from about 35 % to 80 % of the curve estimate. Capped by a cloudless sky and the 8 kW inverter.

## Measured (13-30 Dec 2026, 5-minute rows)
Truth = output just before throttling, moved along the clear-sky curve, up to 45 minutes.

| Method | Typical error | 80 % within |
| --- | --- | --- |
| Voltage alone, days held out | 19 % | 43 % |
| Combined (final constants) | 10 % | 19 % |

The final row uses constants fitted on the same 11 days; with held-out days a similar blend gave 11 % and 23 %.
It reads about 9 % low on average. The shown range held the truth 67 % of the time.

**Limits:** the test only covers clear lead-ins, since the true value is unknown when clouds pass during throttling.
December only; recheck the constants in the hot months. All 14 panels are on MPPT1 as two strings of 7.

## Plan
1. `solar_available.py` + `tests/test_solar_available.py`.
2. `app.py`: `available` in `/solar/live`, `Available (W)` in graph rows; same in `solar_daily.day_graph_rows`.
3. `solar_load_advisor.py`: safe spare from the estimate. `docker-compose.yml`: mount the new module.
4. `static/js/solar_available.js` + css: line under both power flows, graph dataset 8. Check 375 px, desktop, lite.
