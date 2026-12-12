# Solar health and cleaning advisor: design
Approved by Rey on 2026-12-12.

## Why
Know when the panels need cleaning, or when wiring/hardware needs a check, without false alarms from
clouds or throttling. Also replace the fragile GoodWe website login as the main data source.

## System facts
- GoodWe GW8000-ES-C10 (8 kW hybrid, zero export). MPPT1 = 2 string inputs, MPPT2 = 1.
- 14 x TW Solar TWMNH-66HD625 (625 W) = 8,750 Wp. Installed 3rd week of April 2026. No cleaning on record.
- Roof tilt about 15 deg (owner estimate), facing north. Checked against 199 days of history: north had the
  steadiest actual/expected ratio (CV 0.126; flat 0.140, west 0.146, south 0.176, east 0.211).
- Temperature coefficient -0.28 %/C, TWMNH-66HD datasheet. Nameplate photo confirms the model:
  Vmp 40.96 V, Imp 15.26 A, Voc 49.30 V, Isc 16.12 A, bifacial 80 %.
- Battery: CFE-WL15VE, 15.36 kWh each, charging limit 45 C (matches the BMS warning level).
- CSV history starts 2026-05-06 (5 min, PV total only). SEMS+ keeps about 7 weeks of 1-min history.

## Goals
1. Local, read-only inverter polling with SEMS+ as fallback. Failed reads are gaps, never 0 W.
2. Daily metrics in SQLite, in the folder already covered by the weekly NAS/OneDrive backup.
3. Maintenance status per category, with plain-English advice.
4. Solar tab: status card, trend (30d/90d/1y), MPPT balance, cleaning log with before/after gain.

Non-goals: writing any inverter setting, cloud control, forecasting battery use.
Anti-goal: telling Rey to clean panels because of clouds or a full battery.

## Approaches considered
- **Local first, cloud fallback (chosen).** Real daily kWh, frequency and fault codes; survives GoodWe
  changes. Costs one dependency (pyOpenSSL) and an image rebuild.
- Cloud only: no rebuild, but an undocumented API behind a website login.
- Official OpenAPI: GoodWe limits it to organization accounts.

## Rules
Changed after testing on 199 days of history: an index based on Open-Meteo irradiance drifted 0.95-1.18 by
itself (too noisy for a 10 % alert). A calculated clear-sky irradiance drifted only about 2-3 % (1 sd) over
120 usable days, and 10 deg tilt fitted the seasons best (15 deg was the owner's estimate).

- Clear-sky POA: Haurwitz GHI, 13 % diffuse, north-facing plane at ARRAY_TILT_DEG = 10.
- Cell temp = air + POA x 25/800. Expected W = 8750 x POA/1000 x (1 - 0.0028 x (cell - 25)).
- Scored samples: 09:30-13:30, unthrottled, within 5 % of both neighbours. (Window starts at 09:30, not
  10:30, because the battery is often full by 13:30.)
- Throttled = SOC >= 98, or SOC >= 95 with battery charge under 1000 W.
- Clear day = at least 6 scored samples with spread <= 5 %. Day index = their median.
- Current index = 75th percentile of clear days in the last 14 days, needs 4 or more.
- Cleanliness = current index / clean baseline. After a logged cleaning the baseline comes from the next 5
  clear days. Before that it is provisional: 90th percentile of all clear days on record.
- Cleaning suggested: down >= 10 % and strings not flagged.
- Strings: MPPT1 share of power moved >= 10 % from its own normal on 3 clear days, or one MPPT dead.
- ESC register quirk: 35109 (labelled PV2 power) is MPPT2 power; MPPT2 volts/amps are the PV3 registers.
- Open-Meteo: air temperature, rain, cloud cover (information) and the daily expected kWh line.
- Baselines are computed from the permanent daily rows, so there is no separate baselines table.
- Insulation is judged from inverter fault bits; the local registers give no resistance trend.
- Thresholds are starting values, not a published standard. All are constants in one place.

## Left to the builder
Module split, SQL details, chart styling within the existing tab style.
