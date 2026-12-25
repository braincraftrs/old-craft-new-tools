"""Drivers that refuse to do stupid things (MicroPython)."""
from time import ticks_ms, ticks_diff

class Relay:
    """On/off output with minimum times and a longest run."""
    def __init__(self, pin, min_on=60, min_off=120, max_on=None):
        self.pin, self.max_on = pin, max_on
        self.min_on, self.min_off = min_on, min_off
        self.on, self.since = False, ticks_ms()
        self.rested, self.tripped = True, False
        pin(0)

    def seconds(self):
        return ticks_diff(ticks_ms(), self.since) / 1000

    def want(self, on):
        """Ask politely, call often. Returns what is really happening."""
        if self.on and self.max_on and self.seconds() > self.max_on:
            self.tripped = True
        on = on and not self.tripped
        if self.seconds() >= (self.min_on if self.on else self.min_off):
            self.rested = True           # and stays so for weeks
        if on != self.on and (self.rested or self.tripped):
            self.on, self.since, self.rested = on, ticks_ms(), False
            self.pin(1 if on else 0)
        return self.on

    def off(self):
        """Emergency: no waiting."""
        self.on, self.since, self.rested = False, ticks_ms(), False
        self.pin(0)

class Vent:
    """Motor that needs `travel` seconds from shut to open."""
    def __init__(self, up, down, travel=90, step=0.05):
        self.up, self.down = up, down
        self.travel, self.step = travel, step
        self.where, self.moving, self.mark = 1.0, 0, ticks_ms()
        self.target = 0.0                # unknown at start: go shut
        self.extra = 0.2                 # and lean on the end switch
        self.arrived = False

    def stop(self):
        self.up(0)
        self.down(0)
        self.moving = 0

    def tick(self, target=None):
        """Call ten times a second."""
        now = ticks_ms()
        moved = ticks_diff(now, self.mark) / 1000 / self.travel
        self.mark = now
        self.where += self.moving * moved
        if target is not None:
            target = min(1.0, max(0.0, target))
            far = abs(target - self.target) >= self.step
            if far or target in (0, 1) and target != self.target:
                self.target, self.arrived = target, False
        end = {0.0: -self.extra, 1.0: 1 + self.extra}.get(
            self.target, self.target)
        gap = end - self.where
        self.arrived = self.arrived or abs(gap) < 0.01
        want = 0 if self.arrived else (1 if gap > 0 else -1)
        if want != self.moving:
            self.stop()                  # never both relays at once
            if want:
                (self.up if want > 0 else self.down)(1)
            self.moving = want
        if self.moving == 0:
            self.where = min(1.0, max(0.0, self.where))
        return self.where
