"""Three pretend days at the sprout shelf, run through ch29/rinse.py."""
import sys
sys.path[:0] = ["test", "ch14", "ch29"]
import fakes
from fakes import clock
import rinse
from sun import clock as hhmm


def days(n, blocked_from=None):
    """Runs the shelf. Water drains in 8 minutes unless the drain blocks."""
    r, out, water = rinse.Rinser(), [], [0.0]

    def tick(t):
        if rinse.pump.value():
            water[0] = 3.0                       # litres in the lower tray
    clock.tick = tick
    rinse.puddle.read = lambda: 0 if water[0] > 0.5 else 1
    for minute in range(n * 1440):
        hour = minute / 60
        blocked = blocked_from is not None and hour >= blocked_from
        if not blocked:
            water[0] = max(0.0, water[0] - 3.0 / 8)
        if r.step(hour % 24):
            out.append(hhmm(hour % 24))
        clock.now += 60 - rinse.SECONDS if rinse.pump.value() else 60
    return r, out


if __name__ == "__main__":
    r, out = days(2)
    print("two good days, rinses at:", " ".join(out))
    print("  pump ran %d s in all, fault: %s"
          % (rinse.pump.seconds_on(), r.fault))
    r, out = days(2, blocked_from=30)
    print("drain blocks on day 2 at 06:00:", " ".join(out))
    print("  fault:", r.fault)
    assert len(out) < 8 and rinse.pump.value() == 0

    def stop(seconds):
        raise KeyboardInterrupt
    clock.tick, old = None, clock.sleep
    clock.sleep = stop
    try:
        rinse.rinse()
    except KeyboardInterrupt:
        pass
    clock.sleep = old
    assert rinse.pump.value() == 0
    print("stopped in the middle of a rinse: pump is off")

    # the whole program: water stands from the start, and there is no
    # Wi-Fi for the first ten minutes. It must not pump, and it must tell
    rinse.puddle.read, tries = lambda: 0, []

    def tell(text):
        tries.append(text)
        return len(tries) > 10
    before = rinse.pump.seconds_on()
    rinse.run(tell)                          # comes to an end by itself
    assert len(tries) == 11 and rinse.pump.seconds_on() == before
