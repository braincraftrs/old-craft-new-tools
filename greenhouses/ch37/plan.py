"""Tomorrow's forecast in, tonight's plan out. Tries plans on the
simulated house and keeps the cheapest one that is good enough."""
from twin import House, run

def price(hour):
    return 0.10 if hour < 6 or hour >= 22 else 0.24      # euro per kWh

def plan(night, boost, start):
    """Thermostat with an extra-warm stretch before the cheap hours
    end. The soil and the water barrels remember the heat."""
    def control(house, hour, out):
        goal = night + (boost if start <= hour < 6 else 0)
        heat = 12000 if house.t < goal else 0
        vent = min(1.0, max(0.0, (house.t - 24) / 6))
        return {"heat": heat, "vent": vent,
                "screen": 1 if out[1] < 5 else 0}
    return control

def cost(settings, forecast):
    house, total = House(plants=0.6, t=13), 0.0
    for _ in range(2):
        log = run(house, 70, plan(*settings), **forecast)
    total = sum(r[6] / 6000 * price(r[0]) for r in log)
    mean = sum(r[2] for r in log) / len(log)
    return total, min(r[2] for r in log), mean

def best(forecast, boosts=(0, 2, 4), low_ok=8.0, mean_ok=13.0):
    """Cheapest plan that keeps the plants safe and growing."""
    options = []
    for night in (8.5, 9.5, 10.5, 11.5, 12.5, 13.5):
        for boost in boosts:
            for start in (2, 4):
                euro, low, mean = cost((night, boost, start), forecast)
                if low >= low_ok and mean >= mean_ok:
                    options.append((euro, night, boost, start, low, mean))
    return min(options)

if __name__ == "__main__":
    for name, forecast in [("cold night, sunny day",
                            dict(low=-5, high=9, sky=.9)),
                           ("grey and mild", dict(low=2, high=7, sky=.2))]:
        print(name)
        print(f"  thermostat at 12.5 C all night: "
              f"{cost((12.5, 0, 4), forecast)[0]:5.2f} euro")
        for label, boosts in [("best fixed night   ", (0,)),
                              ("best with early heat", (0, 2, 4))]:
            euro, night, boost, start, low, mean = best(forecast, boosts)
            print(f"  {label} {night} C, +{boost} from {start}:00: "
                  f"{euro:5.2f} euro, low {low:.1f}, mean {mean:.1f} C")
