"""A simulated pot, run through ch14/water.py."""
import sys, random, math
sys.path[:0] = ["test", "ch14"]
import fakes, water

def pot(days=7, hose=True, seed=2):
    rng = random.Random(seed); w = water.Waterer(); level = 62.0; log = []; doses = 0
    for q in range(days * 96):                       # every 15 minutes
        h = q / 4 % 24
        if h == 0: w.today = 0
        level -= .03 + .42 * max(0, math.sin((h - 6) / 13 * math.pi)) if 6 < h < 19 else .03
        level = max(3, level)
        fakes.ADC.source = lambda: 2650 - level / 100 * 1470 + rng.gauss(0, 14)
        if w.step(water.moisture()):
            doses += 1
            if hose: level += 7
        log.append((q / 96, level, w.fault))
    return log, doses, w

if __name__ == "__main__":
    log, n, w = pot(); lv = [l for _, l, _ in log]
    print(f"7 days: {min(lv):.0f}% to {max(lv):.0f}%, {n} doses, fault: {w.fault}")
    log, n, w = pot(hose=False)
    print(f"hose fell off: stopped after {n} doses, fault: {w.fault}")
    for mv in (0, 3300):                             # an open pin held at zero, or a short
        fakes.ADC.source = lambda: mv
        w = water.Waterer()
        assert water.moisture() is None and w.step(water.moisture()) is False
    print(f"probe unplugged: fault: {w.fault}")
