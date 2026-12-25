"""What does a mite wash of 300 bees really tell you?"""
from math import exp

def cdf(k, mean):
    """Chance of finding k mites or fewer when you expect `mean`."""
    term = total = exp(-mean)
    for i in range(1, k + 1):
        term *= mean / i
        total += term
    return total

def interval(mites, tail=0.05):
    """The range of true averages that fits this count (90% interval)."""
    def solve(target, k):
        lo, hi = 0.0, 5.0 * mites + 20
        for _ in range(60):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if cdf(k, mid) > target else (lo, mid)
        return lo
    low = 0.0 if mites == 0 else solve(1 - tail, mites - 1)
    return low, solve(tail, mites)

def advice(mites, bees, limit):
    rate = 100 * mites / bees
    low, high = (100 * x / bees for x in interval(mites))
    if rate >= limit:
        word = "treat"
    elif high >= limit:
        word = "count again in two weeks"
    else:
        word = "fine, count again in a month"
    return rate, low, high, word

if __name__ == "__main__":
    print("mites  per 100   likely range   advice at a limit of 2")
    for mites in (0, 1, 3, 5, 6, 9, 15):
        r, low, high, word = advice(mites, 300, 2)
        print(f"{mites:5}  {r:7.1f}   {low:4.1f} to {high:4.1f}   {word}")
