# Solar Health Implementation Plan

**Goal:** Reliable GoodWe data plus a maintenance advisor on the Solar tab.
**Architecture:** Local DTLS/Modbus reader with SEMS+ fallback feeds the existing polling loop unchanged in
shape. A recorder stores 5-min samples in SQLite, a daily rollup scores them, and an advisor reads daily rows.
**Tech stack:** Flask, sqlite3, requests, pyOpenSSL, Chart.js. **Spec:** ../specs/2026-12-12-solar-health-design.md

## Global constraints
- New files under 250 lines. Inverter access is read-only (Modbus function 3 only).
- Failed reads are gaps, never zeros. Voice alerts keep their current sign conventions.
- New .py files go in docker-compose volumes. No restart or deploy without Rey's yes.

## Review focus
- Failed cloud call returns None, not 0 W -> test_solar_source
- Full battery day is not scored as dirty -> test_solar_model
- Cloudy fortnight gives "Insufficient clear data" -> test_solar_advisor
- One dead MPPT gives "Check string", not "Cleaning" -> test_solar_advisor
- Bad CRC / short frame is rejected -> test_goodwe_local

## Tasks
- [ ] 1. `goodwe_local.py`: parse_running, parse_battery, GoodweLocal.read(), discover()
- [ ] 2. `sems_client.py` fixes; `solar_source.py`: SolarSource.poll_local/get_station_data/status
- [ ] 3. `solar_model.py` (clear-sky, expected W), `solar_daily.py` (summarise_day)
- [ ] 4. `solar_store.py`, `solar_weather.py`
- [ ] 5. `solar_advisor.py`: build_health, cleaning_effects
- [ ] 6. `solar_health.py`: blueprint, recorder, history import; wire into app.py, compose, requirements, backup
- [ ] 7. `static/js/solar_health.js`, `static/css/solar_health.css`, Solar tab markup
- [ ] 8. Full test run, container test against the inverter, CODEMAP update
