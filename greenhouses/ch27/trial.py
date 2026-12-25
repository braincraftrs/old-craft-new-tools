"""Three ways to run the same house through the same two days."""
from twin import House, run
from control import Climate

def nobody(house, hour, out):
    return {}

def by_hand(house, hour, out):
    busy = 8 <= hour < 9 or 17 <= hour < 18
    house.set = getattr(house, "set", 0)
    if busy:
        house.set = 0.6 if hour < 9 else 0
    return {"vent": house.set}

def automatic():
    brain = Climate(day=18, night=12)
    def control(house, hour, out):
        return brain.step(house.t, house.vpd, out, out[1] / 800)
    return control

def score(log, low=12, high=28):
    t = [r[2] for r in log]
    good = sum(low <= x <= high for x in t) / len(t)
    wet = sum(r[3] > 93 for r in log) / 6
    return min(t), max(t), 24 * good, wet, sum(r[6] for r in log) / 6e3

if __name__ == "__main__":
    print("                 low   high  hours ok  hours wet  heat kWh")
    for season, day, low, high in [("early March", 65, -4, 9),
                                   ("mid April", 105, 3, 17),
                                   ("late June", 175, 14, 29)]:
        print(season)
        for name, plan in [("nobody", nobody), ("morning and evening",
                            by_hand), ("controller", automatic())]:
            house = House(plants=0.7)
            for _ in range(2):
                log = run(house, day, plan, low=low, high=high, sky=0.9)
            a, b, ok, wet, kwh = score(log)
            print(f"  {name:<20}{a:4.1f}{b:6.1f}{ok:9.1f}{wet:10.1f}"
                  f"{kwh:10.1f}")
