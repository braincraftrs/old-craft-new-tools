"""Whitefly and the wasp that eats it, week by week. A toy model."""

def season(release_week, wasps=60, weeks=16, start=20, dose_weeks=4):
    """Numbers are adults in the house. Returns pests for each week."""
    fly, wasp, out = float(start), 0.0, []
    for week in range(weeks):
        if release_week <= week < release_week + dose_weeks:
            wasp += wasps
        eaten = fly * (1 - 2.718 ** (-0.004 * wasp))
        out.append(round(fly))
        fly = min(60000, (fly - eaten) * 1.9)     # doubles in 8 days
        wasp = 0.6 * wasp + 0.5 * min(eaten, 40 * wasp)
    return out

if __name__ == "__main__":
    print("week            0     3     6     9    12    15")
    for name, week in [("no help", 99), ("help week 8", 8),
                       ("help week 4", 4)]:
        s = season(week)
        print(f"{name:<12}" + "".join(f"{s[i]:6}" for i in range(0, 16, 3)))
