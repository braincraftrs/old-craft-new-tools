"""How hard the air pulls water out of a leaf."""
from math import exp


def vpd(celsius, humidity):
    """Vapour pressure deficit in kPa, taking the leaf to be at air temp."""
    full = 0.6108 * exp(17.27 * celsius / (celsius + 237.3))
    return full * (1 - humidity / 100)


def verdict(v):
    return ("too damp" if v < 0.4 else "seedlings" if v < 0.8
            else "good" if v <= 1.3 else "thirsty" if v <= 2.0 else "stress")


if __name__ == "__main__":
    for t, rh in ((20, 90), (22, 70), (26, 65), (30, 65), (30, 40), (35, 30)):
        v = vpd(t, rh)
        print(f"{t} C, {rh}%  {v:4.2f} kPa  {verdict(v)}")
