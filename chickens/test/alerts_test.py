"""A night of jumpy readings, with and without ch35/alerts.py."""
import sys
sys.path[:0] = ["test", "ch35"]
from fakes import noise
import alerts

if __name__ == "__main__":
    # the damp in the coop over 24 hours, a reading every 10 minutes:
    # it hovers around the limit of 80%, and at 03:00 a drinker tips over
    damp = []
    for i in range(144):
        base = 77 if i < 18 or i > 60 else 79
        if 18 <= i < 42:
            base = 93
        damp.append(base + noise(-3, 3))
    damp[100] = None                         # one lost reading
    naive = sum(1 for d in damp if d is None or d >= 80)
    a = alerts.Alarm("damp", lambda d: d >= 80,
                     "open the vents, find the wet litter")
    said = []
    for i, d in enumerate(damp):
        m = a.check(None if d is None else round(d))
        if m:
            said.append("%02d:%02d %s" % (i // 6, i % 6 * 10, m))
    print("a message for every bad reading: %d messages" % naive)
    print("three in a row, said once: %d messages" % len(said))
    for line in said:
        print("  " + line)
    print(alerts.digest({"home": 6, "flock": 6, "door": "shut", "eggs": 4,
                         "water": 1.4, "low": 3, "high": 11}))
