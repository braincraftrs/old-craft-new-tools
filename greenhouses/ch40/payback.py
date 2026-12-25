"""Which gadget pays for itself? Your numbers go in the table."""
GADGETS = [  # name, price, running cost a year, gain a year, lifetime
    ("Phone thermometer with alarm", 45, 5, 120, 4),
    ("Automatic roof or side vent", 280, 5, 260, 10),
    ("Drip with a plain timer", 220, 10, 420, 8),
    ("Sun-controlled irrigation", 90, 5, 60, 5),
    ("Climate node with VPD", 75, 5, 70, 4),
    ("Thermal screen, home-made", 380, 0, 110, 6),
    ("CO2 enrichment", 650, 260, 150, 8),
    ("LED lamps for winter lettuce", 1900, 1300, 700, 8),
    ("Camera and vision model", 90, 40, 60, 4),
    ("Automatic doser", 420, 60, 80, 6)]

def payback(price, running, gain):
    net = gain - running
    return price / net if net > 0 else None

if __name__ == "__main__":
    rows = sorted(GADGETS, key=lambda g: payback(*g[1:4]) or 99)
    print("                               price  net/year  pays back in")
    for name, price, running, gain, life in rows:
        years = payback(price, running, gain)
        word = "never" if years is None or years > life else (
            f"{years:.1f} years")
        print(f"{name:<31}{price:5}{gain - running:9}   {word}")
