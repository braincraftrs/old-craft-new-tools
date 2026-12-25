"""Synthetic hive sounds, to test ch24/piping.py. Not real recordings."""
import math, random, sys
sys.path[:0] = ["ch24", "code/ch24"]
from piping import pulses, is_piping
RATE = 4000
def hum(sec, r, level=0.25):
    ph = [r.random() * 6.28 for _ in range(6)]; low = 0; out = []
    for i in range(int(sec * RATE)):
        t = i / RATE; low = 0.75 * low + 0.25 * r.gauss(0, 1)
        out.append(level * (low + 0.35 * sum(math.sin(2 * math.pi * f * (1 + 0.01 * math.sin(t * k + 1)) * t + p) / k for k, (f, p) in enumerate(zip((190, 235, 251, 270, 480, 505), ph), 1))))
    return out
def toot(sec, r, hz=400, level=0.6):
    s = hum(sec, r); t0 = 1.0
    for a, d in [(t0, 1.0)] + [(t0 + 1.25 + k * 0.4, 0.22) for k in range(8)]:
        for i in range(int(a * RATE), min(len(s), int((a + d) * RATE))):
            t = i / RATE - a; e = min(1, t / 0.03, (d - t) / 0.03)
            s[i] += level * e * (math.sin(2 * math.pi * hz * t) + 0.4 * math.sin(4 * math.pi * hz * t))
    return s
if __name__ == "__main__":
    r = random.Random(1)
    found = pulses(toot(7, r), RATE)
    print("start  length  pitch   (tooting at 400 Hz in hive hum)")
    for a, b, h in found: print(f"{a:4.2f} s  {b:4.2f} s  {h} Hz")
    assert is_piping(found)
    miss = sum(not is_piping(pulses(toot(7, r, r.uniform(350, 480)), RATE)) for _ in range(20))
    false = sum(is_piping(pulses(hum(7, r), RATE)) for _ in range(40))
    beep = hum(7, r)
    for i in range(RATE, 3 * RATE): beep[i] += .6 * math.sin(2 * math.pi * 440 * i / RATE)
    assert not is_piping(pulses(beep, RATE))
    print(f"missed {miss} of 20, false alarms {false} of 40"); assert miss <= 1 and false == 0
    print("faint piping missed:", sum(not is_piping(pulses(toot(7, r, 400, .12), RATE)) for _ in range(20)), "of 20")
