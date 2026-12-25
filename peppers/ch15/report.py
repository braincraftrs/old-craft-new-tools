"""Turns a day of readings into sentences worth reading."""
from statistics import mean


def report(rows):
    """rows: (hour, air C, humidity %, soil %) for one day."""
    night = [r for r in rows if r[0] >= 21 or r[0] < 6]
    day = [r for r in rows if 9 <= r[0] < 19]
    low, high = min(r[1] for r in night), max(r[1] for r in day)
    warm_night = mean(r[1] for r in night)
    out = []
    if low < 13:
        out.append(f"Night fell to {low:.0f} C. Expect dropped flowers.")
    if warm_night > 24:
        out.append(f"Night stayed at {warm_night:.0f} C. "
                   "New fruit is unlikely until it cools.")
    if high > 32:
        out.append(f"Day reached {high:.0f} C. Shade and water early.")
    damp = sum(r[2] > 85 for r in rows)
    if damp >= 6:
        out.append(f"{damp} hours above 85% humidity. Look for grey mould.")
    if rows[-1][3] < 35:
        out.append("Soil is dry. Water in the morning.")
    return out or ["Nothing to do. Go and look at the plant anyway."]


if __name__ == "__main__":
    from math import cos, pi

    def day(low, high, rh, soil):
        wave = [(1 - cos(2 * pi * (h - 3) / 24)) / 2 for h in range(24)]
        return [(h, low + (high - low) * w, min(100, rh - 35 * w), soil)
                for h, w in enumerate(wave)]

    for name, rows in (("cold spring", day(9, 21, 80, 55)),
                       ("good June day", day(17, 28, 85, 50)),
                       ("heatwave", day(24, 36, 70, 30)),
                       ("wet September", day(14, 20, 110, 70))):
        print(name)
        for line in report(rows):
            print("  " + line)
