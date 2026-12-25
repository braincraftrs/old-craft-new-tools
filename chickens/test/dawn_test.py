"""The lamp's plan through a winter, from ch24/dawn.py."""
import sys
sys.path[:0] = ["test", "ch14", "ch24"]
import fakes
import sun, dawn
from sun import clock

if __name__ == "__main__":
    print("At %.1f north. The lamp makes every day %d hours long."
          % (sun.LAT, dawn.TARGET))
    print("date     sunrise sunset  lamp on  lamp off  lamp hours")
    for name, day in (("1 Sep", 244), ("1 Oct", 274), ("1 Nov", 305),
                      ("21 Dec", 355), ("1 Feb", 32), ("1 Mar", 60),
                      ("15 Apr", 105)):
        up, down = sun.sun(day)
        p = dawn.plan(day)
        if p is None:
            print("%-8s %s   %s   not needed" % (name, clock(up),
                                                clock(down)))
        else:
            print("%-8s %s   %s   %s    %s     %4.1f"
                  % (name, clock(up), clock(down), clock(p[0]),
                     clock(p[1]), p[1] - p[0]))
    on = dawn.plan(355)[0]
    print("21 Dec, minutes after lamp-on: " + ", ".join(
        "%d: %d%%" % (m, 100 * dawn.level(355, on + m / 60) // dawn.FULL)
        for m in (0, 5, 10, 20, 60)))
    assert dawn.level(355, 20.0) == 0            # never in the evening
    # without a clock the lamp stays dark, and says so once it can
    fakes.clock.is_set, said = False, []

    def tell(text):
        said.append(text)
        if len(said) == 3:
            return True                          # the Wi-Fi is back
        return False

    def tick(t):
        assert dawn.lamp.duty() == 0
        if t > 3600:
            raise KeyboardInterrupt
    fakes.clock.tick = tick
    try:
        dawn.run(tell)
    except KeyboardInterrupt:
        pass
    assert len(said) == 3 and "isn't set" in said[0]
    # every lit day ends at sunset and is TARGET hours long
    for day in range(1, 366):
        p, (up, down) = dawn.plan(day), sun.sun(day)
        assert p is None or abs(down - p[0] - dawn.TARGET) < 1e-6
