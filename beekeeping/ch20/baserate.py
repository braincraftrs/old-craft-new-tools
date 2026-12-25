"""How many alarms are true? Works for any detector."""

def alarms(hives, days, events, caught, false_rate):
    """events: real cases. caught: share the detector finds.
    false_rate: chance of a false alarm per hive and quiet day."""
    true = events * caught
    false = (hives * days - events) * false_rate
    return true, false, true / (true + false)

if __name__ == "__main__":
    print("ten hives, 60 days of swarm season, five swarms, 95% caught")
    for rate in (0.05, 0.01, 0.001):
        true, false, share = alarms(10, 60, 5, 0.95, rate)
        print(f"false alarms on {rate:5.1%} of days: "
              f"{true:.1f} true, {false:4.1f} false, "
              f"so {share:.0%} of alarms are real")
