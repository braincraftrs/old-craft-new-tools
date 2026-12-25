"""Learn the real U-value of YOUR house from cold nights."""
import random
from twin import House, run

def night_fit(rows):
    """rows: (inside, outside, heater watts) averages of night hours.
    Straight line through zero: watts = k * difference."""
    top = sum(w * (i - o) for i, o, w in rows)
    return top / sum((i - o) ** 2 for i, o, w in rows)

def nights(u, leak, rng, count=10):
    """Simulated winter nights with a thermostat at 12 C."""
    rows = []
    for _ in range(count):
        low = rng.uniform(-10, 2)
        house = House(u=u, leak=leak, plants=0.5, t=12)
        used = []

        def stat(h, hour, out):
            heat = 15000 if h.t < 12 else 0
            if hour < 5:
                used.append(heat)
            return {"heat": heat}
        log = run(house, 15, stat, low=low, high=low + 8, sky=0.5)
        dark = [r for r in log if 1 <= r[0] < 5]
        used = used[len(used) // 5:]
        rows.append((sum(r[2] for r in dark) / len(dark),
                     sum(r[1] for r in dark) / len(dark),
                     sum(used) / len(used) * rng.gauss(1, 0.03)))
    return rows

if __name__ == "__main__":
    rng = random.Random(2)
    for name, u, leak in [("tight house", 4.0, 0.8), ("after a storm, "
                          "door gap", 4.0, 2.5)]:
        k = night_fit(nights(u, leak, rng))
        print(f"{name}: {k:.0f} W per degree, "
              f"U {k / 158:.1f}, {k * 24 / 1000:.0f} kWh a day per degree")
