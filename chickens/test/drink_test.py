"""Two pretend weeks at the drinker, run through ch23/drink.py."""
import sys
sys.path[:0] = ["test", "ch14", "ch23"]
import fakes
from fakes import clock, noise
import sun, drink

# six hens, about a quarter of a litre each. Day 7 is hot, and from
# day 10 on they are ill and drink half
PLAN = [1.5] * 6 + [3.3] + [1.5] * 2 + [0.8, 0.7, 0.7, 0.8]


class World:
    def __init__(self):
        self.level, self.last, self.fill_at = 5.0, 0.0, None
        self.hour = 0.0                      # since midnight before day 1
        self.chip = fakes.HX711(drink.DATA, drink.SCK)
        self.chip.grams = lambda: (
            self.level * 1000 + noise(-4, 4)
            + (2100 if 8 * 24 + 13 <= self.hour < 8 * 24 + 13.4 else 0))

    def tick(self, t):
        self.hour = t / 3600 + sun.UTC
        day, hour = divmod(self.hour, 24)
        if self.hour > 24 * len(PLAN) + 1:
            raise Done()
        if day in range(len(PLAN)) and 5 <= hour < 21:   # by day
            self.level = max(0.0, self.level - PLAN[int(day)] / 16
                             * (t - self.last) / 3600)
        if self.fill_at is not None and self.hour >= self.fill_at:
            self.level, self.fill_at = 5.0, None
        self.chip.dead = 3 * 24 + 10 <= self.hour < 3 * 24 + 11
        self.last = t


class Done(Exception):
    pass


if __name__ == "__main__":
    w = World()
    clock.now = w.last = -(sun.UTC + 6) * 3600.0   # six in the evening
    clock.tick, said = w.tick, []

    def tell(text):
        day, hour = divmod(w.hour, 24)
        if "drank" in text:                  # the report at midnight
            day, hour = day - 1, 24
        print("%3d  %s  %s" % (
            day + 1, "24:00" if hour == 24 else sun.clock(hour), text))
        said.append(text)
        if "FILL" in text:
            w.fill_at = w.hour + 1           # the keeper comes in an hour

    print("day  time   what it said")
    try:
        drink.run(tell=tell)
    except Done:
        clock.tick = None
    assert sum(1 for t in said if "no reading" in t) == 1
    assert "4 days of drinking less" in said[-1]
    assert sum(1 for t in said if "FILL" in t) == 5
