"""How heavy must the foot be, so the wind can't pull it out?"""
from math import pi

def concrete(lift_kn, factor=1.5, soil=0.3, diameter=0.30):
    """Needed depth in metres of a round concrete foot.
    soil: share of the pull that friction carries (firm ground)."""
    weight = lift_kn * factor * (1 - soil)            # kN to be held
    volume = weight / 23                              # concrete, kN/m3
    return volume / (pi * diameter ** 2 / 4), weight * 1000 / 9.81

if __name__ == "__main__":
    for wind, lift in [(20, 0.85), (30, 1.9), (40, 3.4)]:
        depth, kg = concrete(lift)
        print(f"wind {wind} m/s: pull {lift:.1f} kN per foot, needs "
              f"{kg:3.0f} kg, hole 30 cm x {depth:.1f} m")
