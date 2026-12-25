"""Turns a stream of readings into a few messages worth reading."""


class Alarm:
    """Speaks only when something has been wrong several times in a row,
    says it once, and says once more when it is over."""
    def __init__(self, name, wrong, todo, times=3):
        self.name, self.wrong, self.todo = name, wrong, todo
        self.times, self.row, self.on = times, 0, False

    def check(self, value):
        """Returns a message, or None."""
        if value is None or self.wrong(value):
            self.row += 1
        else:
            self.row = 0
            if self.on:
                self.on = False
                return "%s: back to normal" % self.name
        if self.row >= self.times and not self.on:
            self.on = True
            if value is None:
                return "%s: no reading, check the sensor" % self.name.upper()
            return "%s %s: %s" % (self.name.upper(), value, self.todo)
        return None


def digest(day):
    """One line for the evening. day: a dict of the day's facts."""
    parts = ["%d of %d hens home" % (day["home"], day["flock"]),
             "door %s" % day["door"],
             "%d eggs" % day["eggs"],
             "%.1f l drunk" % day["water"],
             "coop %d to %d C" % (day["low"], day["high"])]
    return "Coop, evening: " + ", ".join(parts) + "."
