"""Is there brood? Compare the nest with the weather, once a day."""
from statistics import mean, pstdev

def slope(xs, ys):
    """How many degrees the nest moves when outside moves by one."""
    mx, my = mean(xs), mean(ys)
    spread = sum((x - mx) ** 2 for x in xs)
    if spread == 0:
        return 0.0
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / spread

def judge(nest, outside):
    """nest, outside: one day of readings, oldest first."""
    warm, wobble = mean(nest), pstdev(nest)
    follows = slope(outside, nest)
    if 33 <= warm <= 36.5 and wobble < 0.7:
        state = "brood"
    elif warm < 30 or follows > 0.3:
        state = "no brood near the probe"
    else:
        state = "unsure"
    return state, round(warm, 1), round(wobble, 2), round(follows, 2)

def lost_brood(states, days=3):
    """True when brood was there and has been missing for some days."""
    recent = states[-days:]
    return ("brood" in states[:-days] and len(recent) == days
            and all(s.startswith("no brood") for s in recent))
