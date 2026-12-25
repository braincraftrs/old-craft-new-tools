"""One year in a colony, counted day by day. A sketch, not a forecast."""
import math

def eggs(day):
    """Eggs laid per day. The queen peaks around the longest day."""
    if day < 25 or day > 300:
        return 0
    return 1500 * math.exp(-((day - 160) / 62) ** 2)

def life(day):
    """Days an adult lives, by the day she emerges."""
    return 190 if day > 245 else 35

def year(start=12000):
    # begin on 1 January with winter bees that die off during spring
    alive = {}                                  # last day -> number of bees
    for i in range(80):
        alive[40 + i] = start / 80
    rows = []
    for day in range(1, 366):
        born = eggs(day - 21) * 0.85            # some brood never emerges
        if born:
            last = day + life(day)
            alive[last] = alive.get(last, 0) + born
        adults = sum(n for last, n in alive.items() if last >= day)
        brood = sum(eggs(day - k) for k in range(21))
        rows.append((day, adults, brood, born))
    return rows

if __name__ == "__main__":
    rows = year()
    for name, day in [("1 March", 60), ("1 May", 121), ("1 July", 182),
                      ("1 October", 274), ("31 December", 365)]:
        _, adults, brood, _ = rows[day - 1]
        print(f"{name:12} {adults:7,.0f} adults {brood:7,.0f} brood")
    low = min(rows[:120], key=lambda r: r[1])
    print(f"lowest in spring: day {low[0]}, {low[1]:,.0f} adults")
