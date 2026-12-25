"""Count bees through one tunnel with two light beams, A outside."""

class Gate:
    """Feed it the state of both beams. It counts complete passages."""

    IN = [(0, 0), (1, 0), (1, 1), (0, 1), (0, 0)]
    OUT = [(0, 0), (0, 1), (1, 1), (1, 0), (0, 0)]

    def __init__(self):
        self.path = [(0, 0)]
        self.came_in = self.went_out = self.turned = 0

    def update(self, a, b):
        now = (a, b)
        if now == self.path[-1]:
            return
        if len(self.path) > 1 and now == self.path[-2]:
            self.path.pop()              # the bee stepped back
        else:
            self.path.append(now)
        if now == (0, 0):                # tunnel is free again
            if self.path == self.IN:
                self.came_in += 1
            elif self.path == self.OUT:
                self.went_out += 1
            else:
                self.turned += 1         # gave up, or two at once
            self.path = [(0, 0)]

    def take(self):
        """Counts since the last call."""
        result = self.came_in, self.went_out, self.turned
        self.came_in = self.went_out = self.turned = 0
        return result
