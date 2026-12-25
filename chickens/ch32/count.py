"""Counts the hens on the perch from a few pictures."""

FLOCK = 6
SURE = 0.4               # how sure the model must be that it is a bird
PERCH = (0.0, 0.0, 1.0, 1.0)     # the part of the picture that counts:
                                 # left, top, right, bottom, from 0 to 1


def birds(found):
    """How many birds one picture shows. found comes from detect.py."""
    n = 0
    for name, score, (left, top, right, bottom) in found:
        x, y = (left + right) / 2, (top + bottom) / 2
        inside = PERCH[0] <= x <= PERCH[2] and PERCH[1] <= y <= PERCH[3]
        if name == "bird" and score >= SURE and inside:
            n += 1
    return n


def head_count(counts):
    """One number from several pictures: the highest count that at
    least two of them agree on. The model misses hens far more often
    than it invents one, so the higher counts are the better ones."""
    for n in sorted(set(counts), reverse=True):
        if counts.count(n) >= 2:
            return n
    return None                      # no two pictures agree


def verdict(n, flock=FLOCK):
    if n is None:
        return "CAMERA: the pictures don't agree. Go and count"
    if n == flock:
        return "all %d on the perch" % flock
    if n < flock:
        return "ONLY %d OF %d ON THE PERCH: go and count" % (n, flock)
    return "%d BIRDS, the flock is %d: look at the picture" % (n, flock)


if __name__ == "__main__":
    import sys
    import detect
    model = detect.Detector()
    counts = [birds(model.find(name)) for name in sys.argv[1:]]
    print(counts, verdict(head_count(counts)))
