"""Score every crop for your house, then fill the beds."""
import json
from pathlib import Path

CROPS = json.loads((Path(__file__).parent / "crops.json").read_text("utf8"))
EASE = {1: 1.0, 2: 0.9, 3: 0.75, 4: 0.55, 5: 0.4}

def mid(pair):
    return sum(pair) / 2

def in_season(crop, first, last):
    """Is it picked for at least a month between these months?"""
    return any(min(b, last) - max(a, first) >= 1 for a, b in crop["pick"])

def score(crop, night_low, light, hours_week, months):
    """Expected euros per m2, marked down for cold, dark and trouble.
    night_low: coldest night you can hold. light: DLI in that season."""
    if (night_low < crop["damage"] or light < 0.6 * crop["dli"][0]
            or not in_season(crop, *months)):
        return 0.0
    warm = max(0.2, min(1.0, 1 - (crop["night"][0] - night_low) / 12))
    bright = min(1.0, light / mid(crop["dli"]))
    ease = EASE[crop["difficulty"]] ** (2 if hours_week < 6 else 1)
    return mid(crop["yield"]) * mid(crop["price"]) * warm * bright * ease

def ranked(**house):
    rows = [(score(c, **house), c) for c in CROPS]
    return sorted((r for r in rows if r[0] > 0),
                  key=lambda r: -r[0])

def plan(beds, **house):
    """Best crop first, but never more than people will buy."""
    beds_left, out = beds, []
    for points, crop in ranked(**house):
        can_sell = crop["sell_per_week"] * mid(crop["weeks"])     # kg
        area = min(beds_left, can_sell / mid(crop["yield"]))
        if area >= 0.5:
            out.append((crop["name"], area))
            beds_left -= area
    return out

if __name__ == "__main__":
    summer = dict(night_low=10, light=20, hours_week=10,
                  months=(6, 10))
    winter = dict(night_low=-4, light=8, hours_week=5,
                  months=(1, 4))
    print("The naive answer:",
          ", ".join(c["name"] for _, c in ranked(**summer)[:5]))
    for label, house in [("Summer, no heat", summer),
                         ("Winter, no heat", winter)]:
        print(label + ", 47 m2 of beds:")
        for name, area in plan(47, **house):
            print(f"   {area:5.1f} m2  {name}")
