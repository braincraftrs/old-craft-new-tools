"""From areas to a growth rate, and to 'when is it ready?'"""
from math import exp, log

def rate(days, areas):
    """Relative growth: slope of log(area). 0.2 means 22% a day."""
    n = len(days)
    ys = [log(a) for a in areas]
    mx, my = sum(days) / n, sum(ys) / n
    slope = (sum((x - mx) * (y - my) for x, y in zip(days, ys))
             / sum((x - mx) ** 2 for x in days))
    return slope, my - slope * mx

def ready(days, areas, wanted, window=5):
    """Day when `wanted` cm2 is reached, from the newest pictures."""
    slope, start = rate(days[-window:], areas[-window:])
    return (log(wanted) - start) / slope if slope > 0 else None

if __name__ == "__main__":
    days = list(range(10, 25, 2))
    tray_a = [round(3 * exp(.20 * (d - 10)), 1) for d in days]
    tray_b = [round(3 * exp(.20 * (d - 10) - .012 * max(0, d - 16) ** 2),
                    1) for d in days]
    for name, areas in [("tray A", tray_a), ("tray B", tray_b)]:
        r = rate(days[-4:], areas[-4:])[0]
        print(f"{name} {areas}\n  grows {exp(r) - 1:.0%} a day, "
              f"150 cm2 on day {ready(days, areas, 150):.0f}")
