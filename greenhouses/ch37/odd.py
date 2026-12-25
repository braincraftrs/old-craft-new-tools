"""Finds days that don't look like the others."""
from statistics import median

def oddness(value, history):
    """How many 'normal spreads' away from the usual value?"""
    mid = median(history)
    spread = median(abs(h - mid) for h in history) * 1.48
    return (value - mid) / max(spread, abs(mid) * 0.03, 1e-9)

def ratios(day):
    """Numbers that should stay put even when the weather changes."""
    return {
        "litres per megajoule": day["water"] / day["sun"],
        "heat per degree": day["heat"] / max(1, day["t"] - day["t_out"]),
        "leaf minus air": day["leaf"] - day["t"],
        "pump amps": day["amps"]}

def look(days):
    """Compare the newest day with the three weeks before it."""
    old, new = [ratios(d) for d in days[-22:-1]], ratios(days[-1])
    found = []
    for name, value in new.items():
        z = oddness(value, [r[name] for r in old])
        if abs(z) > 4:
            found.append((name, value, z))
    return found

if __name__ == "__main__":
    import random
    rng = random.Random(7)

    def day(**change):
        sun, cold = rng.uniform(4, 22), rng.uniform(-4, 10)
        d = {"sun": sun, "water": sun * 0.17 * rng.gauss(1, .06),
             "t": 19 + rng.gauss(0, .5), "t_out": cold,
             "leaf": 0, "amps": 2.1 + rng.gauss(0, .04)}
        d["heat"] = (d["t"] - cold) * 13 * rng.gauss(1, .06)
        d["leaf"] = d["t"] - 1.2 + rng.gauss(0, .2)
        return dict(d, **{k: d[k] * v for k, v in change.items()})
    past = [day() for _ in range(21)]
    for name, change in [("normal day", {}), ("half the drippers blocked",
                          {"water": .55}), ("vent stuck open",
                                            {"heat": 1.6}),
                         ("pump running dry", {"amps": .6})]:
        found = look(past + [day(**change)])
        print(f"{name:<27}", "; ".join(
            f"{n} {v:.2f} ({z:+.0f} spreads)" for n, v, z in found) or "-")
