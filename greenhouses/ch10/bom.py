"""Dimensions in, shopping list out. Prices are my estimates in euros."""
from math import ceil, hypot
from frame import hoop

def parts(length=12.0, width=6.0, wall=1.6, ridge=3.4, gap=1.5):
    pts, _ = hoop(width, wall, ridge)
    arc = sum(hypot(*(b - a)) for a, b in zip(pts, pts[1:]))
    hoops = ceil(length / gap) + 1
    end = width * wall + 0.62 * width * (ridge - wall)   # one end wall
    film = (length + 1.6) * (arc + 1.2)
    m = lambda x: round(x, 1)
    return [  # item, amount, unit, price per unit
        ("Hoop tube 60.3 x 2 mm, galvanised", m(hoops * (arc + .6)), "m", 6.5),
        ("Ground tube 70 x 2 mm, 1.2 m each", hoops * 2, "pcs", 10.8),
        ("Ridge, purlins and rails, 33.7 x 2", m(5 * length), "m", 3.6),
        ("Braces, 33.7 x 2", m(hoops * 11.5 + 24), "m", 3.6),
        ("Cross clamps and brace clamps", hoops * 11, "pcs", 1.6),
        ("Concrete, 30 cm holes, 1.2 m deep", m(hoops * 2 * .085), "m3", 110),
        ("Film, 200 micron, 4 seasons, two layers", m(2 * film), "m2", 1.1),
        ("Blower for the air gap, 40 W", 1, "pcs", 65),
        ("Locking profile, spring wire", m(4 * length + 2 * arc), "m", 2.6),
        ("Twin-wall sheets, ends, 8 mm", m(2 * end * 1.1), "m2", 17),
        ("Timber for ends and base boards", m(2 * length + 40), "m", 3.2),
        ("Sliding or hinged door, 1.2 x 2.0 m", 2, "pcs", 140),
        ("Roll-up side, gearbox and tube", 2, "side", 130),
        ("Insect net for the sides, 1.2 m", m(2 * length * 1.2), "m2", 1.8),
        ("Screws, tape, straps, paint", 1, "lot", 120)]

if __name__ == "__main__":
    total = 0
    for name, amount, unit, price in parts():
        total += amount * price
        print(f"{name:<41}{amount:>6} {unit:<5}{amount * price:>6.0f}")
    print(f"{'Total':<41}{'':>12}{total:>6.0f}")
    print(f"per m2 of floor: {total / 72:.0f} euros, without the "
          "ground, water, power or your time")
