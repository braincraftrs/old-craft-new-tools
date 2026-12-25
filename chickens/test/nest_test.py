"""A pretend day in one nest box, run through ch25/nest.py."""
import sys
sys.path[:0] = ["test", "ch14", "ch23", "ch25"]
import fakes
from fakes import clock, noise
import sun, drink, nest

# (from hour, to hour, weight of the hen, weight of the egg she leaves)
VISITS = [(7.2, 7.9, 2100, 61), (9.0, 9.2, 1850, 0),
          (9.6, 10.4, 1850, 57), (11.5, 12.3, 2400, 66),
          (13.0, 16.6, 2100, 0)]
COLLECT = 17.0


def weight(hour):
    """What the scale under the nest carries: box, straw, eggs and hen."""
    w = 900.0 - 2 * hour                     # the straw dries a little
    for a, b, hen, egg in VISITS:
        if a <= hour < b:
            w += hen + noise(-150, 150)     # she shuffles about
        if hour >= b and hour < COLLECT:
            w += egg
    return w + noise(-3, 3)


def hour_now():
    return clock.now / 3600 + sun.UTC


def tick(t):
    chip.dead = hour_now() >= 20             # somebody trips over the cable
    if hour_now() >= 22:
        raise KeyboardInterrupt


if __name__ == "__main__":
    chip = fakes.HX711(drink.DATA, drink.SCK)
    chip.grams = lambda: weight(hour_now())
    clock.now, clock.tick = (6 - sun.UTC) * 3600.0, tick     # 6 o'clock
    try:
        nest.run()
    except KeyboardInterrupt:
        pass
