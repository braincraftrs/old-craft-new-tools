"""Reads a plant's mood from the thickness of its stem."""
from math import cos, pi

def day_numbers(mm):
    """mm: one day of stem diameters, evenly spaced from midnight.
    Returns growth since midnight and the biggest daily shrinkage."""
    n = len(mm)
    morning = max(mm[:n * 10 // 24])
    after = mm.index(morning)
    low = min(mm[after:])
    return max(mm[-n // 12:]) - mm[0], morning - low

def verdict(growth, shrink, usual):
    """usual: average shrinkage of this plant on well-watered days."""
    if shrink > 1.6 * usual:
        return "thirsty: shrinks %.1f times more than usual" % (
            shrink / usual)
    if growth <= 0:
        return "not growing: look for cold, dark, salt or roots"
    return "happy"

def simulate(growth, shrink, n=144):
    out = []
    for i in range(n):
        hour = 24 * i / n
        dip = max(0.0, -cos(2 * pi * (hour - 2) / 24)) ** 1.3
        out.append(8 + growth * i / n - shrink * dip)
    return out

if __name__ == "__main__":
    for name, g, s in [("normal day", .12, .30), ("forgot to water",
                                                  .02, .55),
                       ("cold roots", -.01, .20)]:
        growth, shrink = day_numbers(simulate(g, s))
        print(f"{name}: growth {growth:+.2f} mm, shrink {shrink:.2f} mm\n"
              f"  {verdict(growth, shrink, 0.28)}")
