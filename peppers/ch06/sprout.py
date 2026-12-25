"""Fit the germination table, then predict a cold windowsill."""

TABLE = {15: 25, 20: 12, 25: 8, 30: 8, 35: 9}      # soil C: days to emerge


def fit(points):
    """Straight line through speed (1/days) against temperature."""
    n = len(points)
    mx = sum(t for t, _ in points) / n
    my = sum(1 / d for _, d in points) / n
    slope = (sum((t - mx) * (1 / d - my) for t, d in points)
             / sum((t - mx) ** 2 for t, _ in points))
    return mx - my / slope, 1 / slope              # base temp, warmth needed


base, need = fit([(t, TABLE[t]) for t in (15, 20, 25)])

if __name__ == "__main__":
    print(f"no growth below about {base:.1f} C")
    print(f"warmth needed: {need:.0f} degree-days")
    places = (("windowsill", 21, 15), ("on the fridge", 24, 22),
              ("heat mat", 28, 28))
    for where, day, night in places:
        mean = min(28, (day + night) / 2)
        print(f"{where:<14}{need / (mean - base):>5.0f} days")
