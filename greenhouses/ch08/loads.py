"""Snow and wind on one hoop, and the tube that survives them."""
import numpy as np
from frame import hoop, truss, solve

def tube(d, t):
    """Outer diameter and wall in mm. Returns I, area, W in metres."""
    a, b = d / 1000, (d - 2 * t) / 1000
    i = np.pi * (a ** 4 - b ** 4) / 64
    return i, np.pi * (a * a - b * b) / 4, i / (a / 2)

def snow(kn_m2, gap, left=1.0, right=1.0, mid=3.0):
    """Weight on the plan area. Steep parts (over 60 degrees) shed it."""
    def load(p, q):
        dx, dy = q - p
        slope = np.degrees(np.arctan2(abs(dy), abs(dx)))
        keep = np.clip((60 - slope) / 30, 0, 1)
        side = left if (p[0] + q[0]) / 2 < mid else right
        return 0, -kn_m2 * keep * side * gap * abs(dx) / np.hypot(dx, dy)
    return load

def wind(speed, gap, width=6.0, wall=1.6, inside=0.2):
    """Side wind from the left. Shape factors follow EN 13031-1."""
    q0 = 0.613 * speed ** 2 / 1000                    # kN/m2
    def load(p, q):
        x, y = (p + q) / 2
        dx, dy = (q - p) / np.hypot(*(q - p))
        out = np.array([-dy, dx])                     # points outwards
        if y < wall:
            c = 0.6 if x < width / 2 else -0.3
        elif x < width * 0.21:
            c = 0.3
        else:
            c = -1.0 if x < width * 0.71 else -0.3
        return tuple(-(c - inside) * q0 * gap * out)
    return load

STEEL, SAFETY = 235e3, 1.1                            # S235, kN/m2

def check(d, t, load, braced=False, factor=1.5):
    """Share of the tube's strength in use, foot lift, movement."""
    pts, bars = hoop()
    n, feet = len(bars), (0, len(pts) - 1)
    if braced:
        pts, extra = truss(pts)
        bars = bars + extra
    big, small = tube(d, t), tube(33.7, 2.0)
    m, react, move = solve(
        pts, bars, load,
        lambda bar: (big if abs(bar[0] - bar[1]) == 1 else small)[:2], feet)
    use = factor * max(m[:n]) * SAFETY / (big[2] * STEEL)
    return use, react[:, 1].min(), np.abs(move[:, :2]).max()

CASES = {"snow 0.8 kN/m2, both sides": lambda g: snow(0.8, g),
         "snow drifted to one side": lambda g: snow(0.8, g, 1.5, 0.5),
         "wind 30 m/s from the side": lambda g: wind(30, g)}

if __name__ == "__main__":
    for d, t, gap, braced in [(60.3, 2.0, 1.5, False),
                              (60.3, 2.0, 1.5, True),
                              (60.3, 2.5, 1.2, True)]:
        print(f"tube {d} x {t} mm, every {gap} m,",
              "with braces" if braced else "bare hoop")
        for name, make in CASES.items():
            use, foot, move = check(d, t, make(gap), braced)
            print(f"  {name:<28}{use:5.0%} of strength,"
                  f"{move * 1000:4.0f} mm, foot {foot:+.1f} kN")
