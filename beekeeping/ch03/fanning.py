"""Do identical bees or varied bees hold a steadier temperature?"""
import random

def simulate(spread, minutes=600, bees=400, seed=7):
    rng = random.Random(seed)
    # Each bee starts fanning at her own temperature.
    limits = [rng.gauss(35.5, spread) for _ in range(bees)]
    temp, history = 35.0, []
    for _ in range(minutes):
        fanning = sum(temp > limit for limit in limits)
        heat_in = rng.uniform(0.2, 0.4)   # brood, sun, a breeze
        cooling = 0.003 * fanning         # each fanner helps a little
        temp += heat_in - cooling
        history.append(temp)
    return history

if __name__ == "__main__":
    for name, spread in [("identical", 0.0), ("varied", 0.6)]:
        tail = simulate(spread)[-300:]
        print(f"{name:10} swing {max(tail) - min(tail):.2f} °C")
