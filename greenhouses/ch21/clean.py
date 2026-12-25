"""Three small habits that turn noisy readings into honest ones."""

def middle(values):
    """Median: one crazy reading can't move it."""
    s = sorted(values)
    return s[len(s) // 2]

class Plausible:
    """Refuse values that are impossible or that jump too fast."""
    def __init__(self, low, high, per_minute):
        self.low, self.high, self.rate = low, high, per_minute
        self.last = None

    def check(self, value, minutes=1):
        if not self.low <= value <= self.high:
            return "impossible"
        jump = 0 if self.last is None else abs(value - self.last)
        self.last = value
        return "jump" if jump > self.rate * minutes else "ok"

class Stuck:
    """A sensor that never changes is usually a dead sensor."""
    def __init__(self, count=30, tolerance=0.0):
        self.count, self.tolerance = count, tolerance
        self.same, self.last = 0, None

    def check(self, value):
        still = (self.last is not None
                 and abs(value - self.last) <= self.tolerance)
        self.same = self.same + 1 if still else 0
        self.last = value
        return "stuck" if self.same >= self.count else "ok"
