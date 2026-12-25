"""What an egg from your own hens costs. Change the numbers to yours."""

HENS = 6
PRICE_OF_HEN = 12.0      # a young hen about to lay
COOP = 450.0             # coop, run, feeder, drinker
COOP_YEARS = 10          # how long the coop lasts
FEED_GRAMS = 120         # layer feed a hen eats a day
FEED_PRICE = 0.75        # per kilo, in small bags
BEDDING = 60.0           # a year, for the flock
EXTRAS = 40.0            # a year: grit, shell, mite powder
EGGS = [250, 200, 160, 130]      # per hen, in her 1st, 2nd... year
MINUTES = 15             # of your time, every day
SHOP = 0.35              # a good egg in the shop


def year(n):
    """Costs and eggs of the flock in year n (0 is the first)."""
    feed = HENS * FEED_GRAMS / 1000 * 365 * FEED_PRICE
    hens = HENS * PRICE_OF_HEN / len(EGGS)
    coop = COOP / COOP_YEARS
    eggs = HENS * EGGS[n]
    return eggs, feed, feed + BEDDING + EXTRAS + hens + coop


if __name__ == "__main__":
    print("year   eggs  feed only  everything  per egg")
    all_eggs = all_cost = 0
    for n in range(len(EGGS)):
        eggs, feed, cost = year(n)
        all_eggs, all_cost = all_eggs + eggs, all_cost + cost
        print("%4d  %5d  %9.0f  %10.0f  %7.2f"
              % (n + 1, eggs, feed, cost, cost / eggs))
    each = all_cost / all_eggs
    print("over %d years: %.2f an egg, the shop asks %.2f"
          % (len(EGGS), each, SHOP))
    print("a week: %.0f eggs, %.1f hours of work"
          % (all_eggs / len(EGGS) / 52, MINUTES * 7 / 60))
    hours = MINUTES / 60 * 365 * len(EGGS)
    print("your pay: %.2f an hour" % ((SHOP - each) * all_eggs / hours))
