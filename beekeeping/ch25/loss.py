"""How wrong is the daily loss when a counter misses a few bees?"""
import random

def day(trips, really_lost, miss_in, miss_out, r):
    """Bees counted out minus bees counted in."""
    def seen(n, miss):               # each bee is missed by chance
        return sum(r.random() >= miss for _ in range(n))
    return seen(trips, miss_out) - seen(trips - really_lost, miss_in)

if __name__ == "__main__":
    r = random.Random(7)
    print("20,000 flights, 400 bees really lost")
    for miss_in, miss_out in [(0.01, 0.01), (0.02, 0.01), (0.05, 0.02)]:
        runs = [day(20_000, 400, miss_in, miss_out, r) for _ in range(20)]
        print(f"misses {miss_in:.0%} in, {miss_out:.0%} out: "
              f"counter says {min(runs)} to {max(runs)} lost")
