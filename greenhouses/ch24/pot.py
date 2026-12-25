"""A plant on a scale: every drop it drinks shows up as lost weight."""

def without_wobbles(grams, big=30):
    """Replace a reading that stands out alone, like a hand on the pot."""
    calm = list(grams)
    for i in range(1, len(grams) - 1):
        a, g, b = grams[i - 1:i + 2]
        if min(abs(g - a), abs(g - b)) > max(big, abs(a - b)):
            calm[i] = (a + b) / 2
    return calm

def drink(grams, minutes=10, jump=10):
    """Split a day of weights into grams in and grams out.
    grams: one reading every `minutes`. Rises are watering."""
    grams = without_wobbles(grams)
    watered = used = pace = 0.0
    hourly = [0.0] * (len(grams) * minutes // 60 + 1)
    for i in range(1, len(grams)):
        step = grams[i] - grams[i - 1]
        if step > jump:                    # water came, the plant drank on
            watered += step + pace
            step = -pace
        elif step < 0:
            pace = -step
        used -= step
        hourly[i * minutes // 60] -= step
    return watered, used, hourly

def night_share(hourly):
    """A healthy crop drinks little in the dark. Leaks don't care."""
    night = sum(hourly[0:5]) + sum(hourly[22:24])
    return night / max(1.0, sum(hourly[:24]))
