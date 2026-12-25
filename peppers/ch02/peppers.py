"""Reads the variety list and works out every bar in the catalogue."""
from datetime import date, timedelta
from pathlib import Path

LAST_COLD, FIRST_FROST = date(2027, 5, 15), date(2027, 10, 25)   # your garden
DATA = Path(__file__).parent.parent / "data" / "varieties.txt"
FIELDS = ("name species shu_low shu_high days height length width "
          "shape colours origin shops notes").split()

# sprout: days on a warm mat; indoors: weeks from sprout to garden
# ideal, limits: air temperature in C; humidity in %; water, sun: 1 to 5
SPECIES = {
    "a": dict(latin="C. annuum", sprout=(8, 14), indoors=8, ideal=(20, 29),
              limits=(13, 34), humidity=(50, 70), water=3, sun=5, fuss=0.0),
    "b": dict(latin="C. baccatum", sprout=(10, 21), indoors=10, ideal=(19, 29),
              limits=(11, 34), humidity=(50, 70), water=3, sun=5, fuss=0.2),
    "c": dict(latin="C. chinense", sprout=(12, 28), indoors=10, ideal=(22, 31),
              limits=(15, 35), humidity=(60, 80), water=3, sun=4, fuss=0.4),
    "f": dict(latin="C. frutescens", sprout=(14, 30), indoors=10,
              ideal=(22, 32), limits=(15, 36), humidity=(60, 80), water=3,
              sun=5, fuss=0.4),
    "p": dict(latin="C. pubescens", sprout=(14, 28), indoors=12,
              ideal=(15, 24), limits=(5, 29), humidity=(60, 75), water=4,
              sun=3, fuss=1.2),
    "w": dict(latin="wild species", sprout=(20, 45), indoors=12,
              ideal=(21, 32), limits=(12, 36), humidity=(50, 75), water=2,
              sun=4, fuss=1.0),
}
FLESHY = ("bell", "flat", "heart")
POTS = ((35, 3), (50, 7), (70, 12), (100, 20), (130, 30), (999, 40))


def number(text):
    """'~85' means our own estimate, '85' came from a seed catalogue."""
    return float(text.lstrip("~")), text.startswith("~")


def load(path=DATA):
    group = None
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("@"):
            group = line[1:].split("|")
        elif line and not line.startswith("#"):
            p = dict(zip(FIELDS, line.split("|")), group=group[0])
            for key in ("shu_low", "shu_high", "days", "height",
                        "length", "width"):
                p[key], guess = number(p[key])
                if key == "days":
                    p["estimate"] = guess
            yield work_out(p)


def work_out(p):
    s = SPECIES[p["species"]]
    p.update({k: v for k, v in s.items() if k not in ("water", "fuss")})
    p["water"] = min(5, s["water"] + (p["shape"] in FLESHY)
                     - (p["shape"] == "bird" and p["species"] == "a"))
    p["pot"] = next(litres for top, litres in POTS if p["height"] <= top)
    sprout = round(sum(s["sprout"]) / 2)
    p["steps"] = (sprout, s["indoors"] * 7, round(p["days"]))
    p["total"] = sum(p["steps"])
    p["sow"] = LAST_COLD - timedelta(sprout + s["indoors"] * 7)
    p["harvest"] = LAST_COLD + timedelta(p["days"])
    p["picking_days"] = max(0, (FIRST_FROST - p["harvest"]).days)
    p["difficulty"] = difficulty(p, s)
    return p


def difficulty(p, s):
    """1 (sow and forget) to 5 (a project). The weights are our judgement."""
    score = s["fuss"]
    score += max(0, s["sprout"][1] - 14) / 20      # slow, uneven seeds
    score += max(0, p["total"] - 130) / 35         # a long season
    score += 0.7 * (p["shape"] == "bell")          # big fruit, picky
    score += 0.3 * (p["height"] > 120)             # needs support
    score += 0.5 * (p["shu_high"] >= 800_000)      # gloves and goggles
    return min(5, max(1, round(0.8 + 0.95 * score)))
