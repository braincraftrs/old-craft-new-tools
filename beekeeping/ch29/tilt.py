"""Has the hive been moved? Uses the direction of gravity."""
from math import acos, degrees, sqrt

def angle(a, b):
    """Degrees between two readings of an accelerometer."""
    dot = sum(x * y for x, y in zip(a, b))
    size = sqrt(sum(x * x for x in a)) * sqrt(sum(x * x for x in b))
    return degrees(acos(max(-1, min(1, dot / size))))

class Guard:
    def __init__(self, rest, limit=12, need=3):
        self.rest, self.limit, self.need = rest, limit, need
        self.count = 0

    def check(self, reading, visit_mode=False):
        """True once, when the hive has clearly been tilted."""
        if visit_mode or angle(self.rest, reading) < self.limit:
            self.count = 0
            return False
        self.count += 1
        return self.count == self.need
