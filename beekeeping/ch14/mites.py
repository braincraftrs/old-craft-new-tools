"""Mites and bees over one year. A toy, but the shape is right."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "ch04"))
from colony import year

DOUBLING = 30        # days, while there is brood

def season(start=30, treat=(), arriving=0.0):
    """treat: {day: share of mites killed}. arriving: mites per day."""
    treat = dict(treat)
    mites, out = float(start), []
    for day, adults, brood, *_ in year():
        if brood > 1000:
            mites *= 2 ** (1 / DOUBLING)
        else:
            mites *= 0.997          # no brood, slow losses
        if 200 <= day <= 280:
            mites += arriving       # robbing and drifting
        mites *= 1 - treat.get(day, 0)
        # In a full brood nest about half of the mites are under caps.
        on_bees = mites * (1 - 0.5 * min(1, brood / 8000))
        out.append((day, mites, 100 * on_bees / adults))
    return out

PLANS = {
    "nothing": {},
    "October only": {285: 0.90},
    "August": {222: 0.90},
    "August and December": {222: 0.90, 350: 0.95},
}

if __name__ == "__main__":
    print(f"{'plan':22}{'1 Aug':>8}{'1 Oct':>8}{'31 Dec':>8}  mites per 100 bees")
    for name, plan in PLANS.items():
        run = season(treat=plan, arriving=1)
        a, b, c = (run[d][2] for d in (212, 273, 364))
        print(f"{name:22}{a:8.1f}{b:8.1f}{c:8.1f}")
