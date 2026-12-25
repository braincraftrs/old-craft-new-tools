"""Turn raw probe numbers into a decision about water."""

def two_point(raw, raw_dry, raw_wet):
    """0 at 'I should have watered yesterday', 100 at 'just drained'.
    Works for any probe, in your soil, without knowing its units."""
    return round(100 * (raw - raw_dry) / (raw_wet - raw_dry))

LIMITS = {  # tension in kPa: start watering above this
    "lettuce": 15, "strawberry": 12, "cucumber": 15, "tomato": 25,
    "pepper": 20, "herbs": 20}

def advice(crop, shallow_kpa, deep_kpa):
    """Two tensiometers: one in the roots, one below them."""
    limit = LIMITS[crop]
    if shallow_kpa < 3:
        return "too wet, stop and look for a leak"
    if shallow_kpa >= limit:
        return "water now"
    if deep_kpa < 5:
        return "wait, water is running past the roots"
    return "fine, about %d%% of the way to dry" % (100 * shallow_kpa / limit)

def dose_mm(depth_cm, now_percent, full_percent):
    """Millimetres (litres per m2) to refill the root zone."""
    return depth_cm * 10 * (full_percent - now_percent) / 100

if __name__ == "__main__":
    print("probe says 1870:", two_point(1870, 2600, 1300), "%")
    for shallow, deep in [(2, 2), (12, 4), (12, 14), (27, 18)]:
        print(f"tomato, {shallow} and {deep} kPa: "
              f"{advice('tomato', shallow, deep)}")
    print(f"refill 30 cm from 22% to 28%: {dose_mm(30, 22, 28):.0f} l/m2")
