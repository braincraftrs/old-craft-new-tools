"""Simulated brood nest that goes broodless, to test ch22/brood.py."""
import math, random, sys
sys.path[:0] = ["ch22", "code/ch22"]
from brood import judge, lost_brood

def day(d, brood, r, outside_mean=18):
    nest, outside, edge = [], [], []
    for q in range(96):
        h = q / 4
        o = outside_mean + 2 * math.sin(d) + 7 * math.sin((h - 9) / 24 * 2 * math.pi)
        lone = 27 + 0.55 * (o - 18)
        n = brood * (34.8 + 0.02 * (o - 18)) + (1 - brood) * lone
        nest.append(n + r.gauss(0, 0.15)); outside.append(o + r.gauss(0, 0.2))
        edge.append(24 + 0.6 * (o - 18) + r.gauss(0, .3))
    return nest, outside, edge

def series(days=40, stop=18, fade=6):
    r = random.Random(3); out = []
    for d in range(days):
        b = 1 if d < stop else max(0, 1 - (d - stop) / fade)
        out.append(day(d, b, r))
    return out

if __name__ == "__main__":
    states = []; first = None
    for d, (n, o, e) in enumerate(series()):
        j = judge(n, o); states.append(j[0])
        if d in (0, 17, 20, 22, 26, 39): print(f"day {d:2}", j)
        if first is None and lost_brood(states): first = d
    assert states[:17] == ["brood"] * 17, states
    print("alert on day", first); assert 20 <= first <= 28
    assert judge([34.9] * 96, [10 + i / 10 for i in range(96)])[0] == "brood"
    print("brood test OK")
