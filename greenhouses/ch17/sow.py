"""When is it safe to plant, and when do I pick? Warmth decides both."""
from datetime import date, timedelta
from math import cos, pi

def outside(day):
    """Average day of the year, near Belgrade. Fit your own station."""
    n = day.timetuple().tm_yday
    return 12.4 - 11.2 * cos(2 * pi * (n - 20) / 365)

def inside(day, heater=None, lift=5.0):
    """Daily average in the house. lift: what the sun adds on its own."""
    t = outside(day) + lift
    return t if heater is None else max(t, heater)

def safe_day(minimum, heater=None, year=2027):
    """First day of the year when the house average stays warm enough."""
    day = date(year, 1, 1)
    while inside(day, heater) < minimum:
        day += timedelta(days=1)
    return day

def pick_day(plant, need, base, heater=None, top=28):
    """Collect degree-days until the crop has had enough."""
    day, total = plant, 0.0
    while total < need:
        total += max(0.0, min(inside(day, heater), top) - base)
        day += timedelta(days=1)
    return day

# degree-days from planting to first harvest, base, coldest average
# day it accepts, days in the nursery. Rough: replace with your own.
CROPS = {"tomato": (750, 10, 15, 45), "cucumber": (370, 12, 17, 25),
         "pepper": (800, 10, 16, 55), "lettuce": (450, 4, 8, 21)}

if __name__ == "__main__":
    print("crop       house        sow      plant    first pick")
    for name, (need, base, low, nursery) in CROPS.items():
        for label, heater in [("no heat", None), ("16 C", 16)]:
            plant = safe_day(low if heater is None else min(low, 16), heater)
            plant = max(plant, date(2027, 2, 15))     # too dark before
            sow = plant - timedelta(days=nursery)
            pick = pick_day(plant, need, base, heater)
            print(f"{name:<10} {label:<9}{sow:%d %b}   {plant:%d %b}"
                  f"   {pick:%d %b}")
