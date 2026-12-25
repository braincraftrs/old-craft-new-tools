"""Which resource is holding the leaf back right now?"""
from math import exp

def light(ppfd):
    """0..1: rises fast, then levels off (tomato-like leaf)."""
    return 1 - exp(-ppfd / 400)

def carbon(ppm):
    """0.95 in outdoor air, 1.4 at 1,000 ppm."""
    return 2.0 * (ppm - 60) / (ppm + 340)

def warmth(t):
    """0..1: nothing at 8 C, best at 25 C, nothing at 40 C."""
    if not 8 < t < 40:
        return 0.0
    return ((t - 8) / 17) * ((40 - t) / 15) ** (15 / 17)

def growth(ppfd, ppm, t):
    return light(ppfd) * carbon(ppm) * warmth(t)

def best_lever(ppfd, ppm, t):
    """What does each realistic change buy, in percent?"""
    now = growth(ppfd, ppm, t)
    moves = {"200 umol more light": growth(ppfd + 200, ppm, t),
             "CO2 to 800 ppm": growth(ppfd, 800, t),
             "3 C warmer": growth(ppfd, ppm, t + 3),
             "3 C cooler": growth(ppfd, ppm, t - 3)}
    return {k: round(100 * (v / now - 1)) for k, v in moves.items()}

if __name__ == "__main__":
    for name, state in {"January, dull": (80, 420, 17),
                        "March, vents shut": (500, 220, 24),
                        "July, noon": (1300, 390, 34)}.items():
        print(name)
        for move, gain in best_lever(*state).items():
            print(f"   {move:<20}{gain:>+5} %")
