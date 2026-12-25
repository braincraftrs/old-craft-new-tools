"""Estimate a flowering date from warmth instead of the calendar."""

def degree_days(temps, base=5.0):
    """Running total of warmth above the base. temps: daily (low, high)."""
    total, out = 0.0, []
    for low, high in temps:
        total += max(0.0, (low + high) / 2 - base)
        out.append(total)
    return out

def day_reached(temps, target, base=5.0):
    for day, total in enumerate(degree_days(temps, base), start=1):
        if total >= target:
            return day
    return None

if __name__ == "__main__":
    import math
    def spring(shift):                  # made-up springs, day 1 = 1 January
        return [(mean - 5, mean + 5) for mean in
                (11 - 11 * math.cos((d - 20) / 365 * 2 * math.pi) + shift
                 for d in range(1, 200))]
    # Suppose last year's black locust opened on day 130.
    target = degree_days(spring(0.0))[129]
    print(f"warmth needed: {target:.0f} degree-days")
    for name, shift in [("cold spring", -1.5), ("warm spring", 1.5)]:
        print(f"{name}: day {day_reached(spring(shift), target)}")
