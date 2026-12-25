"""Compare a hive with its own past and with its neighbours."""
from statistics import median

def robust(values):
    """Middle and typical distance. One wild value changes neither."""
    mid = median(values)
    return mid, 1.4826 * median(abs(v - mid) for v in values)

def unusual(today, history, least=0.3):
    """How far from normal, in steps of 'typical distance'."""
    if len(history) < 7:
        return None                      # not enough to judge
    mid, spread = robust(history)
    return (today - mid) / max(spread, least)

def odd_one_out(gains, limit=3.0, least=0.3):
    """gains: {hive: kilos gained today}. Needs four hives."""
    if len(gains) < 4:
        return []
    mid, spread = robust(list(gains.values()))
    return [h for h, g in gains.items()
            if abs(g - mid) / max(spread, least) > limit]
