"""Listen for queen piping: strong pulses in one narrow band."""
import math

def power(samples, rate, hz):
    """Goertzel filter: the energy at one frequency, in few lines."""
    w = 2 * math.pi * hz / rate
    c, a, b = 2 * math.cos(w), 0.0, 0.0
    for x in samples:
        a, b = x + c * a - b, a
    return (a * a + b * b - c * a * b) / len(samples) ** 2

def frames(samples, rate, ms=50):
    n = rate * ms // 1000
    for i in range(0, len(samples) - n + 1, n):
        yield samples[i:i + n]

def tonality(frame, rate, low=300, high=520, step=10):
    """Share of the frame's energy in its best narrow band."""
    total = sum(x * x for x in frame) / len(frame) / 2 or 1e-12
    best = max(range(low, high + 1, step),
               key=lambda hz: power(frame, rate, hz))
    return power(frame, rate, best) / total, best

def pulses(samples, rate, limit=0.35, shortest=2):
    """(start in s, length in s, pitch) of every tonal pulse."""
    found, run = [], []
    for i, frame in enumerate([*frames(samples, rate), None]):
        share, hz = tonality(frame, rate) if frame else (0, 0)
        if share > limit:
            run.append((i, hz))
        elif run:
            if len(run) >= shortest:
                pitch = sorted(h for _, h in run)[len(run) // 2]
                found.append((run[0][0] * 0.05, len(run) * 0.05, pitch))
            run = []
    return found

def is_piping(found):
    """One long note, then at least four short ones, evenly pitched."""
    for i, (start, length, hz) in enumerate(found):
        after = [p for p in found[i + 1:]
                 if p[0] - start < 6 and abs(p[2] - hz) <= 40]
        if length >= 0.6 and len(after) >= 4:
            return True
    return False
