"""Sunrise, sunset and day length for any place and day.

Plain sums, good to a few minutes. Runs on a computer and on the ESP32.
"""
import time
from math import sin, cos, acos, radians, degrees, pi

LAT, LON = 44.8, 20.5   # your place, degrees north and east (south, west: -)
UTC = 1                 # hours your WINTER clock is ahead of world time


def sun(day, lat=LAT, lon=LON, utc=UTC, dip=-0.83):
    """Sunrise and sunset as hours of the clock, for a day of the year
    (1 = 1 January). dip is how far below the horizon the sun counts
    as down: -0.83 for sunrise and sunset, -6 for the end of dusk."""
    g = 2 * pi * (day - 1) / 365
    tilt = (0.006918 - 0.399912 * cos(g) + 0.070257 * sin(g)
            - 0.006758 * cos(2 * g) + 0.000907 * sin(2 * g))
    late = 229.18 * (0.000075 + 0.001868 * cos(g) - 0.032077 * sin(g)
                     - 0.014615 * cos(2 * g) - 0.040849 * sin(2 * g))
    la = radians(lat)
    x = (sin(radians(dip)) - sin(la) * sin(tilt)) / (cos(la) * cos(tilt))
    if x >= 1:
        return None, None            # polar night
    if x <= -1:
        return 0.0, 24.0             # midnight sun
    half = degrees(acos(x)) / 15     # hours from noon to sunset
    noon = 12 + utc - lon / 15 - late / 60
    return noon - half, noon + half


def day_length(day, lat=LAT):
    up, down = sun(day, lat, 0, 0)
    return 0.0 if up is None else down - up


def clock(h):
    """7.5 becomes '07:30'."""
    m = int(round(h * 60))
    return "%02d:%02d" % (m // 60 % 24, m % 60)


def now():
    """(day of the year, hour) by your winter clock, or None as long as
    the clock isn't set. The board's clock must run on world time."""
    if time.gmtime()[0] < 2026:
        return None
    t = time.gmtime(time.time() + int(UTC * 3600))
    return t[7], t[3] + t[4] / 60


if __name__ == "__main__":
    print("Hours of daylight on the 21st of each month")
    print("month   " + "".join("%5d" % m for m in range(1, 13)))
    for lat in (35, 45, 55):
        row = [day_length(21 + 30.4 * m, lat) for m in range(12)]
        print("%2d north" % lat + "".join("%5.1f" % h for h in row))
    up, down = sun(355)
    print("21 December at 44.8 north, 20.5 east:",
          clock(up), "to", clock(down))
