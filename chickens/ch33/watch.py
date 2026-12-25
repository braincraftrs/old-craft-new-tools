"""Decides whether a picture of the run shows a visitor."""

SURE = 0.4
# The model has no word for fox, marten or raccoon. It gives them the
# name of some other animal on four legs, so all of these count:
FOUR_LEGS = ("dog", "cat", "bear", "sheep", "horse", "cow",
             "elephant", "zebra", "giraffe")


def visitor(found):
    """The name the model gives the animal it is surest of, or None."""
    best = None
    for name, score, box in found:
        if name in FOUR_LEGS and score >= SURE:
            if best is None or score > best[1]:
                best = (name, score)
    return best[0] if best else None


class Watch:
    """Speaks when two pictures in a row show an animal."""
    def __init__(self):
        self.row = 0

    def look(self, found):
        name = visitor(found)
        self.row = self.row + 1 if name else 0
        if self.row == 2:
            return "ANIMAL AT THE COOP (the model calls it a %s)" % name
        return None
