"""A made-up day of weather that behaves like a real one."""
from math import cos, pi
from sun import elevation, clear_watts

def outside(day, hour, lat=45, low=8, high=20, sky=0.7, rh=70):
    """Temperature (C), sunlight (W/m2), humidity (g/m3), wind (m/s)."""
    from air import water
    mid, half = (low + high) / 2, (high - low) / 2
    t = mid - half * cos(2 * pi * (hour - 4) / 24)     # coldest at 4 am
    sun = sky * clear_watts(elevation(lat, day, hour))
    wind = 1.0 + 2.0 * max(0.0, -cos(2 * pi * (hour - 2) / 24))
    dew_share = rh / 100 * water(mid, 100) / water(t, 100)
    return t, sun, water(t, 100 * min(0.98, dew_share)), wind
