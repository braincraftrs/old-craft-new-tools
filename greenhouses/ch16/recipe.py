"""Target in mg per litre in, grams of each salt out."""
SALTS = {  # share of each element by weight
    "calcium nitrate": {"N": .155, "Ca": .19},
    "potassium nitrate": {"N": .13, "K": .3652},
    "monopotassium phosphate": {"P": .2269, "K": .2822},
    "magnesium sulphate": {"Mg": .091, "S": .12},
    "iron chelate 10%": {"Fe": .10}}

# Which salt fixes which element, in this order. Nitrogen comes along
# with calcium and potassium.
ORDER = [("Ca", "calcium nitrate"), ("P", "monopotassium phosphate"),
         ("K", "potassium nitrate"), ("Mg", "magnesium sulphate"),
         ("Fe", "iron chelate 10%")]

def recipe(target, litres, water=None):
    """water: what your tap already contains, in mg per litre.
    Returns grams of each salt and what you really get."""
    got = dict.fromkeys(target, 0.0)
    got.update(water or {})
    grams = {}
    for element, salt in ORDER:
        need = max(0.0, target[element] - got[element])
        need /= SALTS[salt][element]                  # mg of salt per l
        grams[salt] = need * litres / 1000
        for e, share in SALTS[salt].items():
            got[e] = got.get(e, 0) + need * share
    return grams, got

TANK_A = {"calcium nitrate", "iron chelate 10%"}
GENERAL = {"N": 150, "P": 31, "K": 210, "Ca": 90, "Mg": 24, "Fe": 1}
TAPS = {"rain water": {}, "hard tap water": {"Ca": 95, "Mg": 22},
        "half and half": {"Ca": 47, "Mg": 11}}

if __name__ == "__main__":
    grams, _ = recipe(GENERAL, litres=1000)
    print("for 1,000 litres, or 10 litres of 100x stock in each tank")
    for salt, g in sorted(grams.items(), key=lambda x: x[0] not in TANK_A):
        tank = "A" if salt in TANK_A else "B"
        print(f"   tank {tank}  {salt:<25}{g:7.1f} g")
    print("nitrogen you really get, target 150 mg/l:")
    for name, water in TAPS.items():
        print(f"   {name:<16}{recipe(GENERAL, 1000, water)[1]['N']:5.0f}")
