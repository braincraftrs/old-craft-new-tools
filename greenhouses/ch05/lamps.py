"""How many lamps close the gap, and what do they eat?"""

def lamps(area, have, want, watts=320, efficacy=3.0, hours=16,
          on_target=0.85, price=0.20):
    """efficacy: micromoles per joule. Returns lamps, kWh, euros a day."""
    gap = max(0.0, want - have)                      # mol/m2/day
    ppfd = gap * 1e6 / (hours * 3600)                # umol/m2/s needed
    one = watts * efficacy * on_target               # umol/s per lamp
    count = -(-ppfd * area // one)                   # round up
    kwh = gap * 1e6 * area / (efficacy * on_target) / 3.6e6
    return ppfd, int(count), kwh, kwh * price

if __name__ == "__main__":
    for what, area, want in [("4 m2 of seedlings", 4, 12),
                             ("47 m2 of lettuce", 47, 14),
                             ("47 m2 of tomatoes", 47, 20)]:
        p, n, kwh, eur = lamps(area, 4.6, want)
        print(f"{what:<19}{p:4.0f} umol/m2/s {n:3d} lamps "
              f"{kwh:6.1f} kWh/day  EUR {eur:5.2f}/day")
