"""One season on the back of an envelope, before you buy anything."""

def season(area, kg_per_m2, price, loss=0.15, bench=0.65,
           running_per_m2=9.0, hours_per_m2=1.6,
           build_per_m2=55.0, years=10):
    """All prices in euros. Returns income, profit and pay per hour."""
    beds = area * bench                     # paths grow nothing
    income = beds * kg_per_m2 * (1 - loss) * price
    running = area * running_per_m2         # seed, feed, film, power
    build = area * build_per_m2 / years     # the house, spread out
    profit = income - running - build
    hours = area * hours_per_m2
    return income, profit, profit / hours

if __name__ == "__main__":
    print("tomatoes, 72 m2 unheated     income  profit  per hour")
    for label, kg, price in [
            ("first year, sold wholesale", 9, 0.9),
            ("first year, sold direct", 9, 2.5),
            ("third year, sold direct", 16, 2.5),
            ("third year, 10% lost, top price", 16, 3.2)]:
        loss = 0.10 if "10%" in label else 0.15
        i, p, h = season(72, kg, price, loss)
        print(f"{label:<32}{i:>6.0f}{p:>8.0f}{h:>9.1f}")
