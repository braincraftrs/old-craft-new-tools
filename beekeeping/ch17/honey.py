"""Small sums for the honey room."""

def blend(*buckets):
    """Water content of a mix. Each bucket is (kg, water percent)."""
    total = sum(kg for kg, _ in buckets)
    return sum(kg * water for kg, water in buckets) / total

def dry(kg, water, target):
    """Kilos of water that must leave to reach the target percent."""
    dry_matter = kg * (100 - water) / 100
    return kg - dry_matter / (1 - target / 100)

def plan(kg, jar_g=500, loss=0.03):
    """Full jars, after what sticks to buckets and sieves."""
    return int(kg * (1 - loss) * 1000 // jar_g)

if __name__ == "__main__":
    print(f"20 kg at 17.0% with 10 kg at 19.4%: "
          f"{blend((20, 17.0), (10, 19.4)):.1f}%")
    print(f"30 kg from 19.0% down to 17.8%: "
          f"{dry(30, 19.0, 17.8):.2f} kg of water must go")
    print(f"30 kg fills {plan(30)} jars of 500 g")
