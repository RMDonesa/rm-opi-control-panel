"""Expected output of the panels: sun position, clear-sky irradiance and heat loss.

Times are local (Asia/Manila). Method and tuning: docs/superpowers/specs/2026-12-12-solar-health-design.md
"""
import math

LAT, LON, TZ_MERIDIAN = 6.1164, 125.1716, 120
ARRAY_WP = 14 * 625
ARRAY_TILT_DEG = 10      # roof is about 15 deg, facing north; 10 fits 7 months of output with half the seasonal drift
TEMP_COEFF = -0.0028     # per deg C, TW Solar TWMNH-66HD625 (nameplate model)
DIFFUSE = 0.13
DEFAULT_AIR_C = 31.0


def clear_sky_poa(t):
    """Irradiance on the roof (W/m2) at local time `t` under a cloudless sky."""
    day, hour = t.timetuple().tm_yday, t.hour + t.minute / 60
    g = 2 * math.pi * (day - 1 + (hour - 12) / 24) / 365
    eot = 229.18 * (0.000075 + 0.001868 * math.cos(g) - 0.032077 * math.sin(g)
                    - 0.014615 * math.cos(2 * g) - 0.040849 * math.sin(2 * g))
    dec = (0.006918 - 0.399912 * math.cos(g) + 0.070257 * math.sin(g) - 0.006758 * math.cos(2 * g)
           + 0.000907 * math.sin(2 * g) - 0.002697 * math.cos(3 * g) + 0.00148 * math.sin(3 * g))
    angle = math.radians((hour * 60 + eot + 4 * (LON - TZ_MERIDIAN)) / 4 - 180)

    def cos_incidence(lat):
        return math.sin(lat) * math.sin(dec) + math.cos(lat) * math.cos(dec) * math.cos(angle)

    up = cos_incidence(math.radians(LAT))
    if up < 0.1:
        return 0.0
    orbit = 1 + 0.033 * math.cos(2 * math.pi * day / 365)
    ghi = 1098 * up * math.exp(-0.057 / up) * orbit          # Haurwitz
    # A plane tilted north sees the sun like a flat roof that much further north.
    facing = max(0.0, cos_incidence(math.radians(LAT + ARRAY_TILT_DEG)))
    return (1 - DIFFUSE) * ghi * facing / up + DIFFUSE * ghi


def expected_w(poa, air_c):
    cell = (DEFAULT_AIR_C if air_c is None else air_c) + poa * 25 / 800
    return ARRAY_WP * poa / 1000 * (1 + TEMP_COEFF * (cell - 25))


def is_throttled(soc, batt_w):
    """Zero export: with the battery full the inverter holds the panels back."""
    if soc is None:
        return False
    return soc >= 98 or (soc >= 95 and (batt_w or 0) < 1000)
