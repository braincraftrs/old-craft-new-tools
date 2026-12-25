"""Counts eggs by weighing a nest box. The logic runs anywhere."""

HEN = 1000           # grams: more than this on the nest is a hen
EGG = 60             # grams: a usual egg
SMALLEST = 35        # grams: lighter than this isn't an egg
LONG = 3.0           # hours: a hen that sits this long gets a message


class Nest:
    def __init__(self):
        self.rest = None         # the weight with no hen on the nest
        self.since = None        # hour at which the hen sat down
        self.before = None       # the reading before this one
        self.eggs = 0
        self.told = False

    def feed(self, grams, hour):
        """Give it every reading. Returns a sentence, or None."""
        said = None
        if self.rest is None:
            self.rest = grams
        elif grams > self.rest + HEN:                # a hen is on it
            if self.since is None:
                self.since, self.told = hour, False
            elif hour - self.since > LONG and not self.told:
                self.told = True
                said = "a hen has sat for %d hours" % LONG
        elif self.before is not None and abs(grams - self.before) < 8:
            change = grams - self.rest               # the nest is at rest
            if self.since is not None and change >= SMALLEST:
                n = max(1, int(change / EGG + 0.5))
                self.eggs += n
                said = "%d egg%s, %d g, after %d minutes" % (
                    n, "s" if n > 1 else "", change,
                    (hour - self.since) * 60)
            elif change <= -SMALLEST:
                said = "eggs collected"
                self.eggs = 0
            self.rest, self.since = grams, None
        self.before = grams
        return said


def run(tell=print):
    """On the board: weighs once a minute with the scale of Chapter 23."""
    import time
    import drink, sun            # the scale, and the time of day
    box, start, before = Nest(), time.time(), None
    while True:
        kg = drink.litres()      # a litre of water weighs a kilogram
        if kg is None:
            said = drink.SILENT
        else:                    # hours since the start: no midnight in them
            said = box.feed(kg * 1000, (time.time() - start) / 3600)
        if said and said != before:
            when = sun.now()
            tell("NEST %s  %s" % (sun.clock(when[1]) if when else "?", said))
        before = said
        time.sleep(60)
