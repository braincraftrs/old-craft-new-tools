"""A pretend door on a cord, run through ch22/door.py."""
import sys
sys.path[:0] = ["test", "ch14", "ch22"]
import fakes
from fakes import clock
import sun, door

NEEDS = 12.0             # seconds to let the door down
SLOWER = 0.8             # a motor that lifts turns more slowly


class World:
    """cord is how much of it is off the reel: 0 with the door at the top,
    1 with the door just shut, more than 1 when the cord lies slack."""
    def __init__(self):
        self.cord, self.most, self.last = 1.0, 1.0, 0.0
        self.in_the_way = lambda hour: False
        self.snapped = self.dead_switch = False
        self.opened = None
        door.TOP.read = lambda: 0 if self.height() >= 1 else 1
        door.BOTTOM.read = lambda: (
            0 if self.height() <= 0 and not self.dead_switch else 1)

    def height(self):
        """Where the door is: 0 is shut, 1 is open."""
        if self.snapped:
            return 0.0
        return max(0.3 if self.in_the_way(self.hour) else 0.0,
                   1 - self.cord)

    def tick(self, t):
        turn, self.last = (t - self.last) / NEEDS, t
        self.hour = (t - self.start) / 3600
        if door.UP.value():
            self.cord = max(0.0, self.cord - turn * SLOWER)
            if self.height() >= 1:
                self.opened = sun.clock(self.hour)
        if door.DOWN.value():
            self.cord += turn
        self.most = max(self.most, self.cord)


class Done(Exception):
    pass


def day(w, name, date, online=lambda hour: True):
    """Runs the door from midnight to midnight, winter clock, and prints
    what it said. date is the day of the year."""
    w.start = w.last = clock.now = (
        (date - 1) * 86400.0 - sun.UTC * 3600)
    w.hour, said = 0.0, []

    def tick(t):
        w.tick(t)
        if w.hour >= 24:
            raise Done()

    def tell(text):
        if not online(w.hour):
            return False
        said.append((sun.clock(w.hour), text))
        if text == "DOOR: open" or text == "DOOR: shut":    # is it true?
            assert w.height() == (1 if text == "DOOR: open" else 0)

    clock.tick = tick
    try:
        door.run(tell)
    except Done:
        clock.tick = None
    print(name)
    line = " "
    for t, text in said:
        event = " %s %s" % (t, text[6:])
        if line != " ":
            line += " |"
        if len(line + event) > 76:
            print(line)
            line = " "
        line += event
    print(line)
    assert door.UP.value() == 0 and door.DOWN.value() == 0
    return said


if __name__ == "__main__":
    w = World()
    day(w, "21 June", 172)
    day(w, "21 December", 355)
    dusk = sun.sun(356, dip=door.DUSK)[1]
    w.in_the_way = lambda hour: dusk <= hour < dusk + 0.03
    day(w, "22 December, a hen in the doorway for two minutes", 356)
    w.in_the_way = lambda hour: hour >= 12
    said = day(w, "23 December, a stone in the doorway from noon on", 357)
    assert "can't shut" in said[-1][1] and w.height() == 1
    w.in_the_way = lambda hour: False
    w.dead_switch = True
    said = day(w, "24 December, the bottom switch is dead", 358)
    assert "can't shut" in said[-1][1] and w.height() == 1
    print("  most cord off the reel: %.1f times the door's way" % w.most)
    w.dead_switch, w.snapped, w.cord = False, True, 1.0
    before = door.UP.seconds_on()
    said = day(w, "25 December, the cord has snapped", 359)
    assert len(said) == 3 and "didn't open" in said[1][1]
    assert door.UP.seconds_on() - before < 25    # it tried once
    w.snapped, w.cord, clock.is_set = False, 1.0, False
    said = day(w, "26 December, nobody has set the clock", 360)
    assert len(said) == 1 and w.cord == 1.0      # it didn't move
    clock.is_set = True
    said = day(w, "27 December, no Wi-Fi from 6 to 9", 361,
               lambda hour: not 6 <= hour < 9)
    print("  in fact the door was open at", w.opened)
    assert said[1][0] == "09:00"
