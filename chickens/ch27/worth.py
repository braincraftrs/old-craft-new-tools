"""Are sprouts cheaper feed than the grain they are made from?"""

GRAIN_PRICE = 0.30       # a kilo of barley
DRY = 0.87               # share of the grain that isn't water
LOST = 0.18              # dry matter the seedling burns while it grows
YIELD = 5.0              # kilos of sprouts from a kilo of grain
MINUTES = 10             # of your time a day, by hand
HENS, GRAMS = 6, 30      # hens, and grams of sprouts a hen a day


def kilo_of_grain():
    """What one kilo of grain turns into, and what the food in it costs."""
    food = DRY * (1 - LOST)                  # kilos of dry matter left
    return {"sprouts": YIELD, "water": 1 - food / YIELD,
            "grain per kilo of food": GRAIN_PRICE / DRY,
            "sprouts per kilo of food": GRAIN_PRICE / food}


if __name__ == "__main__":
    k = kilo_of_grain()
    print("1 kg of barley becomes %.0f kg of sprouts, %.0f%% water"
          % (k["sprouts"], 100 * k["water"]))
    print("a kilo of real food costs %.2f as grain, %.2f as sprouts"
          % (k["grain per kilo of food"], k["sprouts per kilo of food"]))
    for lost in (0.07, 0.18, 0.47):
        print("  if %2.0f%% is lost: %.2f"
              % (100 * lost, GRAIN_PRICE / (DRY * (1 - lost))))
    grain = HENS * GRAMS / YIELD * 365 / 1000
    print("%d hens, %d g a day: %.0f kg of grain a year, %.2f in money,"
          % (HENS, GRAMS, grain, grain * GRAIN_PRICE))
    print("  and %.0f hours of your time" % (MINUTES * 365 / 60))
