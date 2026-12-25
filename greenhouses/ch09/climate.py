"""Heater, vent and fan sizes from the shape of the house."""
U = {"single film": 6.8, "double film": 4.0, "8 mm twin-wall": 3.4,
     "16 mm twin-wall": 2.3, "single glass": 6.0}     # W/m2K

def heater_watts(cover, volume, inside, outside, material,
                 changes=1.0, screen=False, spare=1.15):
    """Coldest-night heat loss, plus a margin."""
    u = U[material] * (0.65 if screen else 1.0)
    through = u * cover * (inside - outside)
    leaks = 0.33 * changes * volume * (inside - outside)
    return (through + leaks) * spare

def summer_air(floor, light=0.6, sun=900, warmer=5, to_water=0.5):
    """m3 of air per hour that keeps the house `warmer` above outside."""
    heat = floor * light * sun * (1 - to_water)
    return heat / (0.33 * warmer)

def fog_litres(floor, light=0.6, sun=900, share=0.3):
    """Litres of fog per hour that remove this share of the sunlight."""
    return floor * light * sun * share / 680

if __name__ == "__main__":
    floor, cover, volume = 72, 158, 200
    print("Heater for 15 C inside when it is -12 C outside:")
    for m in U:
        a = heater_watts(cover, volume, 15, -12, m) / 1000
        b = heater_watts(cover, volume, 15, -12, m, screen=True) / 1000
        print(f"   {m:<17}{a:5.1f} kW    with a screen {b:5.1f} kW")
    air = summer_air(floor)
    print(f"Summer air: {air:,.0f} m3/h, {air / volume:.0f} air changes "
          f"an hour, {air / floor:.0f} m3/h per m2")
    print(f"Vents without fans: {0.18 * floor:.0f} m2 low and the same "
          "again high up")
    print(f"Fog: {fog_litres(floor):.0f} litres an hour at noon")
