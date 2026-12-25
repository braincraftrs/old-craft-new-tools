"""One sunny April day in an unheated house, vents shut or open."""
from twin import House, run

def shut(house, hour, out):
    return {"vent": 0}

def by_hand(house, hour, out):
    return {"vent": 0.5 if 9 <= hour < 17 else 0}

if __name__ == "__main__":
    for name, plan in [("vents shut", shut), ("open 9 to 5", by_hand)]:
        house = House(plants=0.4)                     # young crop
        for _ in range(2):                            # first day settles
            log = run(house, control=plan, low=4, high=17, sky=0.95)
        t = [row[2] for row in log]
        rh = [row[3] for row in log]
        print(f"{name:<12} low {min(t):4.1f} C   high {max(t):4.1f} C   "
              f"hours over 95% RH: {sum(r > 95 for r in rh) / 6:4.1f}")
