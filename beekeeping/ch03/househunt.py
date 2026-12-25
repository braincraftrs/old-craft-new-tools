"""A swarm picks a home. No scout ever compares two sites."""
import random

SITES = {"hollow oak": 0.9, "wall cavity": 0.7, "old chimney": 0.3}
SCOUTS, QUORUM = 200, 15

def choose(seed, log=None):
    rng = random.Random(seed)
    resting, dancing, visiting = SCOUTS, [], []
    for step in range(1, 2000):
        # 1. Resting scouts search alone, or follow a random dancer.
        for _ in range(resting):
            if rng.random() < 0.002:
                site = rng.choice(list(SITES))
            elif dancing and rng.random() < 0.001 * len(dancing):
                site = rng.choice(dancing)[0]
            else:
                continue
            visiting.append([site, 5])          # five steps on site
            resting -= 1
        # 2. Enough scouts in one place at once? Decision made.
        counts = {s: sum(v[0] == s for v in visiting) for s in SITES}
        if log is not None:
            log.append(counts)
        winner = max(counts, key=counts.get)
        if counts[winner] >= QUORUM:
            return winner, step
        # 3. Returning scouts dance longer for a better site.
        for v in visiting:
            v[1] -= 1
        for site, left in visiting:
            if left == 0:
                dancing.append([site, round(12 * SITES[site] ** 2) + 1])
        visiting = [v for v in visiting if v[1] > 0]
        # 4. Every dance fades, so old news dies out by itself.
        for d in dancing:
            d[1] -= 1
        resting += sum(d[1] <= 0 for d in dancing)
        dancing = [d for d in dancing if d[1] > 0]
    return None, step

if __name__ == "__main__":
    wins = {}
    for seed in range(500):
        site, _ = choose(seed)
        wins[site] = wins.get(site, 0) + 1
    print(wins)
