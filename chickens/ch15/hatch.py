"""An incubator calendar, and how many hens to expect from it."""
import datetime

HATCH_RATE = 0.7         # share of eggs that hatch, a careful guess
PULLETS = 0.5            # share of chicks that are female


def calendar(start):
    """The dates that matter, from the day the eggs go in."""
    day = lambda n: start + datetime.timedelta(days=n)
    return [(day(0), "eggs in: 37.5 C, turn 5 or 6 times a day"),
            (day(10), "candle: take out clear eggs"),
            (day(18), "stop turning, more damp, lid stays shut"),
            (day(21), "hatch day: leave them to dry off"),
            (day(23), "what hasn't hatched by now won't")]


def expect(eggs):
    """Chicks, pullets, and the chance of at least one cockerel."""
    chicks = eggs * HATCH_RATE
    return chicks, chicks * PULLETS, 1 - PULLETS ** round(chicks)


if __name__ == "__main__":
    for date, job in calendar(datetime.date(2027, 3, 1)):
        print(date.strftime("%a %d %b"), " ", job)
    for eggs in (6, 12, 24):
        chicks, pullets, risk = expect(eggs)
        print("%2d eggs: about %2.0f chicks, %2.0f of them hens. "
              "At least one cockerel: %.0f%%"
              % (eggs, chicks, pullets, 100 * risk))
