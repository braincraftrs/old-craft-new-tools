"""Teach a 15 euro colour sensor to count plant light.
Rows: eight colour channels, then the reading of a good meter."""
import numpy as np

def fit(rows):
    rows = np.asarray(rows, float)
    x = np.column_stack([rows[:, :8], np.ones(len(rows))])
    k, *_ = np.linalg.lstsq(x, rows[:, 8], rcond=None)
    return k

def ppfd(channels, k):
    return float(np.dot(channels, k[:8]) + k[8])

def simulate(kind, n, rng):
    """Made-up readings: sunlight or a pink LED lamp, plus noise."""
    shape = {"sun": [.55, .75, .85, .95, 1, .98, .95, .9],
             "led": [.10, .90, .25, .10, .10, .15, 1.6, .7]}[kind]
    true = rng.uniform(20, 1200, n)
    weight = np.array([.10, .12, .13, .14, .14, .13, .12, .12])
    raw = true[:, None] * np.array(shape) / np.dot(shape, weight)
    return np.column_stack([raw * rng.normal(1, .02, (n, 8)), true])

if __name__ == "__main__":
    rng = np.random.default_rng(4)
    sun, led = simulate("sun", 40, rng), simulate("led", 40, rng)
    for name, train in [("sun only", sun), ("sun and lamp",
                                            np.vstack([sun, led]))]:
        k = fit(train)
        for test_name in ("sun", "led"):
            t = simulate(test_name, 200, rng)
            err = np.mean([abs(ppfd(r[:8], k) / r[8] - 1) for r in t])
            print(f"taught with {name:<13} used under {test_name}: "
                  f"error {err:5.1%}")
