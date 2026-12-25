"""A week of weather, watered by a timer and by the sun."""
from math import pi, sin
from lightsum import SunWater

DAYS = [2400, 700, 500, 1900, 2600, 2700, 900]      # J/cm2 outside

def simulate(joules, water, k=2.1, slab=None):
    """k: what the crop REALLY drinks, ml per joule. slab: litres/m2."""
    given = drained = drunk = 0.0
    low = slab[0]
    for step in range(16 * 60):                     # 5:00 to 21:00
        hour = 5 + step / 60
        watts = joules * 1e4 * pi / 2 / (16 * 3600) * sin(
            pi * (hour - 5) / 16)
        use = watts * 60 / 1e4 * k / 1000
        slab[0] -= use
        drunk += use
        dose = water(hour, watts)
        if dose:
            over = max(0.0, slab[0] + dose - 9.0)   # slab holds 9
            over = max(over, 0.06 * dose)           # some runs through
            slab[0] += dose - over
            given, drained = given + dose, drained + over
            if hasattr(water, "drain"):
                water.drain(dose, over)
        low = min(low, slab[0])
    return given, drained, drunk, low

class Timer:
    """Ten shots a day, whatever the weather."""
    def __call__(self, hour, watts):
        return 0.4 if 7 <= hour < 17 and hour % 1 < 0.01 else 0

class Sun:
    def __init__(self):
        self.brain = SunWater()

    def __call__(self, hour, watts):
        self.brain.add_sun(watts, 60)
        return self.brain.shot if self.brain.due(hour, 5, 21) else 0

    def drain(self, dose, over):
        self.brain.watered(dose, over)

if __name__ == "__main__":
    for name, water in [("timer", Timer()), ("sun", Sun())]:
        slab, total = [8.5], [0.0, 0.0]
        print(f"{name}\n  sun J/cm2  given  drunk  drain  driest slab")
        for day, joules in enumerate(DAYS):
            g, d, use, low = simulate(joules, water, slab=slab)
            total[0] += g
            total[1] += d
            print(f"  {joules:8}{g:8.1f}{use:7.1f}{d / g:7.0%}"
                  f"{low / 9:9.0%}")
            if name == "sun":
                water.brain.end_of_day(joules)
        print(f"  week: {total[0]:.1f} l/m2 given, "
              f"{total[1]:.1f} wasted")
