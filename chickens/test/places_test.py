"""The door and the lamp in ten places round the world.

Each place is typed into a copy of ch14/sun.py, as a reader would do it.
Then the programs run through a day in June and one in December. Where
the sun really stands is worked out a second time here, by another
method and from world time alone, to check what they did.
"""
import sys
from math import sin, cos, asin, atan2, radians, degrees
sys.path[:0] = ["test", "ch22", "ch24"]
import fakes
from fakes import clock

PLACES = [("Honolulu", 21.3, -157.9, -10), ("Seattle", 47.6, -122.3, -8),
          ("New York", 40.7, -74.0, -5), ("Reykjavik", 64.1, -21.9, 0),
          ("London", 51.5, -0.1, 0), ("Belgrade", 44.8, 20.5, 1),
          ("Tromso", 69.6, 19.0, 1), ("Delhi", 28.6, 77.2, 5.5),
          ("Sydney", -33.9, 151.2, 10), ("Auckland", -36.8, 174.8, 12)]


def height(lat, lon):
    """Degrees by which the sun stands above the horizon at this moment.
    The short formula of the Astronomical Almanac."""
    n = 9861.5 + clock.now / 86400               # days since 2000, noon
    g = radians((357.528 + 0.9856003 * n) % 360)
    way = radians((280.460 + 0.9856474 * n + 1.915 * sin(g)
                   + 0.020 * sin(2 * g)) % 360)
    lean = radians(23.439)
    up = atan2(cos(lean) * sin(way), cos(way))
    tilt = asin(sin(lean) * sin(way))
    star = 6.697375 + 0.0657098242 * n + clock.now / 3600
    turn = radians((star * 15 + lon) % 360) - up
    la = radians(lat)
    return degrees(asin(sin(la) * sin(tilt)
                        + cos(la) * cos(tilt) * cos(turn)))


def move_to(lat, lon, utc):
    """Loads sun.py, door.py and dawn.py afresh for another place."""
    text = open("ch14/sun.py").read()
    for old, new in (("LAT, LON = 44.8, 20.5 ",
                      "LAT, LON = %s, %s " % (lat, lon)),
                     ("UTC = 1 ", "UTC = %s " % utc)):
        assert text.count(old) == 1
        text = text.replace(old, new)
    space = {"__name__": "sun"}
    exec(text, space)
    sun = fakes.Module()
    for name, value in space.items():
        setattr(sun, name, value)
    sys.modules["sun"] = sun
    for name in ("door", "dawn"):
        sys.modules.pop(name, None)
    import door, dawn
    return sun, door, dawn


class Done(Exception):
    pass


def one_day(run, date, utc, watch):
    """Runs a program from midnight to midnight on the winter clock."""
    start = clock.now = (date - 1) * 86400.0 - utc * 3600

    def tick(t):
        watch((t - start) / 3600)
        if t - start >= 86400:
            raise Done()
    clock.tick = tick
    try:
        run()
    except Done:
        clock.tick = None


def near(a, b, what):
    assert abs(a - b) < 0.5, "%s: %.1f degrees and not %.1f" % (what, a, b)


if __name__ == "__main__":
    print("place      door, 21 June   door, 21 Dec    lamp, midwinter")
    for place, lat, lon, utc in PLACES:
        sun, door, dawn = move_to(lat, lon, utc)
        line = "%-9s" % place
        for date in (172, 355):
            at = {"open": False, "times": []}
            door.TOP.read = lambda: 0 if at["open"] else 1
            door.BOTTOM.read = lambda: 1 if at["open"] else 0

            def follow(hour):
                if door.UP.value() and not at["open"]:
                    at["open"] = True
                    at["times"].append((hour, height(lat, lon)))
                if door.DOWN.value() and at["open"]:
                    at["open"] = False
                    at["times"].append((hour, height(lat, lon)))
            one_day(lambda: door.run(lambda text: True), date, utc, follow)
            if at["times"]:
                (a, up), (b, down) = at["times"]
                line += "  %s to %s" % (sun.clock(a), sun.clock(b))
                if b < door.LATEST:
                    near(down, door.DUSK, place + ", shut")
                assert up > 0 and a >= door.EARLIEST
            else:
                line += "  stays shut    "
                assert lat > 66 and date == 355
        lit = []

        def look(hour):
            if (dawn.lamp.duty() > 0) != (len(lit) % 2 == 1):
                lit.append((hour, height(lat, lon)))
        one_day(lambda: dawn.run(lambda text: True),
                355 if lat > 0 else 172, utc, look)
        if lit:
            (a, dark), (b, light) = lit
            line += "  %s to %s" % (sun.clock(a), sun.clock(b))
            assert light > 0 and b - a < 14
        else:
            line += "  stays dark"
            assert lat > 66
        print(line)
