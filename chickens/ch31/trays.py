"""A tray a day: what to soak, what to rinse and what to feed."""

HENS = 6
GRAMS_A_HEN = 30         # fresh sprouts a hen gets a day
DAYS = 7                 # from soaking to feeding
YIELD = 5.0              # grams of sprouts from one gram of dry grain


def grain_a_day(hens=HENS):
    """Grams of dry grain to soak each evening."""
    return hens * GRAMS_A_HEN / YIELD


def today(day):
    """What to do on a day, counted from the day you start (0)."""
    jobs = []
    if day >= DAYS:
        jobs.append("FEED tray %d: %d g, after looking and smelling"
                    % (day % DAYS + 1, HENS * GRAMS_A_HEN))
    jobs.append("soak %d g of grain for tray %d overnight"
                % (grain_a_day(), day % DAYS + 1))
    if day >= 1:
        jobs.append("drain tray %d and spread it out"
                    % ((day - 1) % DAYS + 1))
    if day >= 2:
        n = min(day - 1, DAYS - 2)
        jobs.append("rinse and drain %d tray%s twice"
                    % (n, "" if n == 1 else "s"))
    return jobs


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:                # python3 ch31/trays.py 23
        print("\n".join(today(int(sys.argv[1]))))
        sys.exit()
    print("%d hens, %d g of sprouts each, %d trays"
          % (HENS, GRAMS_A_HEN, DAYS))
    print("dry grain: %d g a day, %.1f kg a month"
          % (grain_a_day(), grain_a_day() * 30 / 1000))
    for day in (0, 1, 2, 7, 8):
        print("day %d" % day)
        for job in today(day):
            print("   " + job)
