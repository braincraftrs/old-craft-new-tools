"""What has a sensor to save before it pays for itself?"""

def yearly_cost(price, years, upkeep_hours, hourly, data=0):
    """price: parts. upkeep: repairs, batteries, looking at charts."""
    return price / years + upkeep_hours * hourly + data

def break_even(cost, trip_cost, honey_price):
    return cost / trip_cost, cost / honey_price

if __name__ == "__main__":
    print(f"{'':28}{'€/year':>7}{'trips':>7}{'kg honey':>10}")
    for name, price, upkeep, data in [
            ("own scale, time is free", 80, 0, 0),
            ("own scale, time counts", 80, 6, 0),
            ("commercial system", 422, 1, 60),
            ("temperature only", 25, 2, 0)]:
        cost = yearly_cost(price, 4, upkeep, 15, data)
        trips, kilos = break_even(cost, trip_cost=12, honey_price=8)
        print(f"{name:28}{cost:7.0f}{trips:7.1f}{kilos:10.1f}")
