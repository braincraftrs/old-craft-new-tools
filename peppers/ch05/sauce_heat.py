"""Estimate how hot a sauce will be before you make it."""

DRY_PART = 0.10      # fresh pods are roughly nine tenths water


def sauce_shu(peppers, total_grams):
    """peppers: list of (grams of fresh pod, catalogue SHU).

    Catalogue figures describe dried pods, so fresh pods count for less.
    """
    heat = sum(grams * DRY_PART * shu for grams, shu in peppers)
    return heat / total_grams


if __name__ == "__main__":
    for name, peppers, total in (
            ("jalapeno sauce", [(300, 5_000)], 600),
            ("habanero sauce", [(150, 250_000)], 600),
            ("half and half", [(150, 5_000), (150, 250_000)], 600),
            ("one Reaper pod", [(6, 1_640_000)], 600)):
        print(f"{name:<16}{sauce_shu(peppers, total):>7,.0f} SHU")
