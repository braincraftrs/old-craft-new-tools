"""What does a set point cost? Heating energy, month by month."""
from math import cos, pi
from climate import U

# Monthly averages for Belgrade, 1991-2020. Use your own station.
MEAN = [1.0, 3.0, 7.5, 12.6, 17.3, 21.0, 22.8, 23.0, 18.2, 13.0, 7.6, 2.2]
SUN = [1.4, 2.1, 3.2, 4.5, 5.3, 5.9, 6.3, 5.6, 4.2, 2.7, 1.6, 1.1]  # kWh/m2/d

def kwh(setpoint, cover=158, floor=72, material="double film",
        screen=False, months=range(12), swing=5.0):
    """Hour by hour through an average day of each month."""
    total = 0.0
    for m in months:
        for h in range(24):
            out = MEAN[m] - swing * cos(2 * pi * (h - 3) / 24)
            night = h < 7 or h > 18
            u = U[material] * (0.65 if screen and night else 1) + 0.4
            need = u * cover * max(0, setpoint - out) / 1000
            sun = 0 if night else SUN[m] * 0.35 * floor / 12
            total += 30.4 * max(0, need - sun)
    return total

if __name__ == "__main__":
    print("kWh per m2 of floor    all year   Mar to Nov   with screen")
    for t in (3, 8, 12, 16, 20):
        spring = range(2, 11)
        print(f"never below {t:>2} C {kwh(t) / 72:12.0f}"
              f"{kwh(t, months=spring) / 72:13.0f}"
              f"{kwh(t, months=spring, screen=True) / 72:14.0f}")
