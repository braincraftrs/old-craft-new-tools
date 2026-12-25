"""How much of the greenhouse can a roof of panels carry?"""
SUN = [1.4, 2.1, 3.2, 4.5, 5.3, 5.9, 6.3, 5.6, 4.2, 2.7, 1.6, 1.1]
HEAT = [0, 0, 830, 20, 0, 0, 0, 0, 0, 0, 810, 0]     # kWh, 8 C, March to Nov

def month(kwp, m, loads, battery=0.0):
    """loads: kWh a day, day part and night part.
    Returns kWh a day made, used directly or from battery, bought."""
    made = kwp * SUN[m] * 0.80
    by_day, by_night = loads
    direct = min(made, by_day)
    stored = min(battery, made - direct, by_night / 0.9)
    used = direct + 0.9 * stored
    return made, used, by_day + by_night - used

if __name__ == "__main__":
    pumps_fans = (1.6, 0.5)              # electronics, pump, fans, blower
    print("electronics, pump and fans only (2.1 kWh a day)")
    for kwp, battery in [(0.5, 0), (1.0, 0), (1.0, 1.0), (2.0, 2.0)]:
        rows = [month(kwp, m, pumps_fans, battery) for m in range(12)]
        used = sum(r[1] for r in rows) / 12
        worst = min(r[1] for r in rows) / 2.1
        print(f"  {kwp} kWp, {battery} kWh battery: covers "
              f"{used / 2.1:4.0%} of the year, {worst:4.0%} of December")
    pump = [h / 3.2 for h in HEAT]       # heat pump, spring COP
    made = [2.0 * s * 0.8 * 30.4 for s in SUN]
    print("heat pump in March needs", round(pump[2]), "kWh")
    print("2 kWp makes", round(made[2]), "but mostly at the wrong hours")
