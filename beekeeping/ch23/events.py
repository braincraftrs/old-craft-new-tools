"""Find sudden weight changes and say what they might mean."""
from statistics import median

def steps(kg, window=4, threshold=0.8):
    """Yield (index, jump) where the level shifts and stays."""
    jumps = [0.0] * len(kg)
    for i in range(window, len(kg) - window + 1):
        jumps[i] = median(kg[i:i + window]) - median(kg[i - window:i])
    for i, jump in enumerate(jumps):
        near = jumps[max(0, i - window):i + window + 1]
        biggest = max(near, key=abs)
        if abs(jump) >= threshold and jump == biggest:
            if near.index(jump) == min(i, window):    # first of a tie
                yield i, jump

def explain(jump, hive_was_open):
    if hive_was_open:
        return "you did this: check the inspection log"
    if jump <= -5:
        return "ALERT: box removed, theft or a fallen hive"
    if jump < 0:
        return "ALERT: possible swarm, go and look"
    return "rain, snow or something on the lid"
