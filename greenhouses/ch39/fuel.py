"""The same warmth from different sources."""
SOURCES = [  # name, euro per unit, kWh per unit, efficiency, kg CO2/kWh
    ("electric heater", 0.20, 1.0, 1.00, .30),
    ("heat pump, air to air", 0.20, 1.0, 3.20, .30),
    ("natural gas, m3", 0.65, 9.5, 0.92, .20),
    ("propane, kg", 1.60, 12.8, 0.92, .23),
    ("wood pellets, kg", 0.30, 4.8, 0.85, .03),
    ("firewood, kg", 0.12, 4.0, 0.65, .02)]

def per_kwh(price, energy, efficiency):
    return price / energy / efficiency

if __name__ == "__main__":
    need = 23 * 72               # 8 C, March to November, 72 m2
    print(f"{need} kWh a season        ct/kWh  euro a season  kg CO2")
    for name, price, energy, eff, co2 in SOURCES:
        p = per_kwh(price, energy, eff)
        print(f"{name:<24}{100 * p:7.1f}{need * p:12.0f}"
              f"{need * co2 / eff:10.0f}")
