"""What treats do to a laying hen's ration."""

EATS = 120               # grams of layer feed a hen eats a day
# per cent dry matter, protein and calcium, as fed
LAYER = (89, 16.0, 3.5)      # layer feed, from the bag
GRAIN = (86, 8.1, 0.04)      # maize, the main part of scratch
SPROUTS = (14, 1.7, 0.01)    # fresh barley sprouts: mostly water


def ration(grams, treat):
    """Protein and calcium, in grams a day. A hen eats until she is
    full, so every gram of dry matter in a treat pushes feed out."""
    feed = EATS - grams * treat[0] / LAYER[0]
    return [(feed * LAYER[i] + grams * treat[i]) / 100 for i in (1, 2)]


if __name__ == "__main__":
    full = ration(0, GRAIN)
    print("layer feed only: %.1f g protein, %.1f g calcium" % tuple(full))
    print("treat a day     protein  calcium   of the full ration")
    for name, grams, treat in (("scratch 12 g", 12, GRAIN),
                               ("scratch 18 g", 18, GRAIN),
                               ("scratch 40 g", 40, GRAIN),
                               ("scratch 60 g", 60, GRAIN),
                               ("sprouts 30 g", 30, SPROUTS),
                               ("sprouts 100 g", 100, SPROUTS)):
        p, c = ration(grams, treat)
        print("%-14s %6.1f g  %5.1f g   %3.0f%% and %3.0f%%"
              % (name, p, c, 100 * p / full[0], 100 * c / full[1]))
