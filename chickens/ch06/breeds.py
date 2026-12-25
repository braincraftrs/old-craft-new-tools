"""Reads the breed table and answers questions about it."""

KG = 0.4536              # kilos in a pound


def load(path="data/breeds.txt"):
    breeds = []
    for line in open(path, encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        f = [x.strip() for x in line.split("|")]
        breeds.append({"name": f[0], "eggs": f[1], "laying": int(f[2]),
                       "kg": (float(f[3]) * KG, float(f[4]) * KG),
                       "cold": f[5], "calm": int(f[6]),
                       "broody": int(f[7]), "note": f[8]})
    return breeds


def choose(breeds, cold=False, calm=1, laying=1, broody=(0, 4)):
    """The breeds that are at least this calm and this good at laying,
    broody between the two numbers, and cold hardy if you ask for it."""
    return [b["name"] for b in breeds
            if b["calm"] >= calm and b["laying"] >= laying
            and broody[0] <= b["broody"] <= broody[1]
            and (b["cold"] == "y" or not cold)]


if __name__ == "__main__":
    breeds = load()
    print(len(breeds), "breeds in the table")
    for name, wish in (
            ("a cold garden, children, plenty of eggs",
             dict(cold=True, calm=4, laying=4)),
            ("eggs above all, never broody",
             dict(laying=4, broody=(0, 0))),
            ("calm hens that will sit on eggs",
             dict(calm=4, broody=(3, 4)))):
        print(name + ":")
        print("   " + ", ".join(choose(breeds, **wish)))
